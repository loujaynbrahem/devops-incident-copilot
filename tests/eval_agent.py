import asyncio
import os
import time
from pathlib import Path

from dotenv import load_dotenv

from src.agent.agent import run_agent

load_dotenv()

REQUIRED_TOOLS = {"check_container_status", "read_logs", "search_runbook"}

API = {"facts": ["memory", "137", "oom"], "source": "docker_oom_killed.md"}
NGINX = {"facts": ["proxy_pas"], "source": "nginx_restart_loop.md"}
DB = {"facts": ["no space left", "disk"], "source": "linux_disk_full.md"}

CASES = [
    {"q": "My api service keeps restarting. What is wrong?", **API},
    {"q": "The api container was killed. Why?", **API},
    {"q": "Why does the api keep crashing and coming back?", **API},
    {"q": "api is unstable, please investigate.", **API},
    {"q": "nginx is down. Diagnose it.", **NGINX},
    {"q": "My nginx container is stuck restarting. Help.", **NGINX},
    {"q": "The website behind nginx is unreachable. What broke?", **NGINX},
    {"q": "nginx keeps failing to start, what should I do?", **NGINX},
    {"q": "The db container exited. What happened?", **DB},
    {"q": "My database stopped writing. What is wrong?", **DB},
    {"q": "Why did the db crash?", **DB},
    {"q": "db is not running anymore, investigate.", **DB},
]


async def evaluate():
    rows = []
    for i, case in enumerate(CASES, start=1):
        start = time.time()
        try:
            result = await run_agent(case["q"])
            answer = (result["answer"] or "").lower()
            used = {t["tool"] for t in result["tools_used"]}
            tools_ok = REQUIRED_TOOLS <= used
            fact_ok = any(f in answer for f in case["facts"])
            source_ok = case["source"] in answer
        except Exception as e:
            print("ERROR:", str(e)[:80])
            tools_ok = fact_ok = source_ok = False
        secs = round(time.time() - start)
        rows.append((i, case["q"], tools_ok, fact_ok, source_ok, secs))
        print(f"{i:>2}. tools={tools_ok} fact={fact_ok} source={source_ok} ({secs}s)")

    n = len(rows)
    def pct(k): return round(100 * sum(r[k] for r in rows) / n)
    def yn(b): return "yes" if b else "no"
    model = os.getenv("MODEL_NAME")

    lines = [
        "# Evaluation results",
        "",
        f"Model: `{model}` | Date: {time.strftime('%Y-%m-%d')} | Cases: {n}",
        "",
        f"- All 3 tools used: **{pct(2)}%**",
        f"- Correct root cause mentioned: **{pct(3)}%**",
        f"- Correct runbook cited: **{pct(4)}%**",
        "",
        "| # | Question | Tools | Cause | Source | Seconds |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r[0]} | {r[1]} | {yn(r[2])} | {yn(r[3])} | {yn(r[4])} | {r[5]} |")

    out = Path("docs") / f"eval-{model.replace(':', '-')}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("Saved", out)


asyncio.run(evaluate())
