import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from src.ingestion.ingest import get_store

ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = ROOT / "data" / "sample_logs"

mcp = FastMCP("devops-incident-tools")


def _services():
    return sorted(p.stem for p in LOG_DIR.glob("*.log"))


@mcp.tool()
def read_logs(service: str, lines: int = 20) -> str:
    """Return the last N log lines of a service (for example nginx, api, db)."""
    if service not in _services():
        return f"Unknown service '{service}'. Available: {', '.join(_services())}"
    lines = max(1, min(lines, 200))
    content = (LOG_DIR / f"{service}.log").read_text(encoding="utf-8").splitlines()
    return "\n".join(content[-lines:])


@mcp.tool()
def check_container_status(service: str) -> str:
    """Return status, restart count, exit code and OOM flag of a container."""
    data = json.loads((LOG_DIR / "containers.json").read_text(encoding="utf-8"))
    for container in data:
        if container["name"] == service:
            return json.dumps(container, indent=2)
    names = ", ".join(c["name"] for c in data)
    return f"Unknown container '{service}'. Available: {names}"


@mcp.tool()
def search_runbook(query: str, k: int = 3) -> str:
    """Search the DevOps runbooks and return the most relevant passages with their source file."""
    results = get_store().similarity_search(query, k=k)
    return "\n\n".join(
        f"[{i}] (source: {r.metadata['source']})\n{r.page_content}"
        for i, r in enumerate(results, start=1)
    )


if __name__ == "__main__":
    mcp.run()
