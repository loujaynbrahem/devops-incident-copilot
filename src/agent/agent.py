import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI

load_dotenv()

ROOT = Path(__file__).resolve().parents[2]
MODEL = os.getenv("MODEL_NAME")
MAX_STEPS = 8

llm = AsyncOpenAI(base_url=os.getenv("LLM_BASE_URL"), api_key=os.getenv("LLM_API_KEY"))

SERVER = StdioServerParameters(
    command=sys.executable,
    args=["-m", "src.mcp_server.server"],
    cwd=str(ROOT),
    env=dict(os.environ),
)

SYSTEM_PROMPT = """You are a DevOps incident assistant. Follow these steps in order:
1. Call check_container_status for the affected service.
2. Call read_logs for the same service.
3. Call search_runbook with a query built from the evidence (for example "exit code 137 out of memory"), not from the user's words.
4. Write the final answer.

Rules:
- The only services are nginx, api and db.
- Use only facts from the tool results. Never invent anything.
- Sources are runbook file names that appear in the search_runbook results (for example docker_oom_killed.md). Never list tool names as sources.
- Never tell the user to call a tool. You call the tools yourself.

Answer format (fill in each part, do not repeat these instructions):
Diagnosis: one sentence
Evidence: facts from the status and the logs
Fix: numbered steps from the runbook
Sources: runbook file names"""


def to_openai_tools(mcp_tools):
    return [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description or "",
                "parameters": t.inputSchema,
            },
        }
        for t in mcp_tools
    ]


async def run_agent(question: str) -> dict:
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = to_openai_tools((await session.list_tools()).tools)

            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question},
            ]
            tools_used = []
            nudges = 0

            for _ in range(MAX_STEPS):
                response = await llm.chat.completions.create(
                    model=MODEL, messages=messages, tools=tools, temperature=0
                )
                msg = response.choices[0].message

                if not msg.tool_calls:
                    needed = {"check_container_status", "read_logs", "search_runbook"}
                    missing = needed - {t["tool"] for t in tools_used}
                    if missing and nudges < 2:
                        nudges += 1
                        messages.append(msg.model_dump(exclude_none=True))
                        messages.append({
                            "role": "user",
                            "content": f"Not finished. You must still call: {', '.join(sorted(missing))}. Call them now.",
                        })
                        continue
                    return {"answer": msg.content, "tools_used": tools_used}

                messages.append(msg.model_dump(exclude_none=True))
                for call in msg.tool_calls:
                    args = call.function.arguments or "{}"
                    args = json.loads(args) if isinstance(args, str) else args
                    result = await session.call_tool(call.function.name, args)
                    text = result.content[0].text if result.content else ""
                    tools_used.append({"tool": call.function.name, "args": args})
                    messages.append(
                        {"role": "tool", "tool_call_id": call.id, "content": text}
                    )

            return {"answer": "Stopped: too many steps without a final answer.", "tools_used": tools_used}
