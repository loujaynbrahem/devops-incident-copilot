import asyncio

from src.agent.agent import run_agent

questions = [
    "My api service keeps restarting. What is wrong and how do I fix it?",
    "nginx is down. Diagnose it.",
    "The db container exited. What happened?",
]


async def main():
    for q in questions:
        result = await run_agent(q)
        print("Q:", q)
        print("TOOLS:", [(t["tool"], t["args"]) for t in result["tools_used"]])
        print("A:", result["answer"])
        print("=" * 60)


asyncio.run(main())
