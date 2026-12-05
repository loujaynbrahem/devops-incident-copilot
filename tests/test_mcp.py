import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]

params = StdioServerParameters(
    command=sys.executable,
    args=["-m", "src.mcp_server.server"],
    cwd=str(ROOT),
)


async def main():
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("TOOLS:", [t.name for t in tools.tools])

            calls = [
                ("read_logs", {"service": "api", "lines": 5}),
                ("check_container_status", {"service": "api"}),
                ("search_runbook", {"query": "container exit code 137"}),
                ("read_logs", {"service": "../../.env"}),
            ]
            for name, args in calls:
                result = await session.call_tool(name, args)
                print(f"\n--- {name} {args}")
                print(result.content[0].text[:400])


asyncio.run(main())
