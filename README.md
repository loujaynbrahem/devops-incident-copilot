# DevOps Incident Copilot

![CI](https://github.com/loujaynbrahem/devops-incident-copilot/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.12-blue)

> An AI agent (RAG + MCP + local LLM) that diagnoses infrastructure incidents by checking container status, reading logs, and searching runbooks. It runs fully local, with no API key.

## Problem

When a service breaks, engineers lose time switching between logs, container status, and documentation. This agent does the investigation and answers with a diagnosis, a fix, and its sources.

## How it works

![architecture](docs/architecture.png)

UI: the web page built by Gradio where the user types.
FastAPI: the receptionist. It receives the question, checks it's valid and passes it on, a rejected request gets an automatic 422 error with a clear message, and the agent never starts.
Agent: the manager. It decides what to do next, and it keeps going until it has an answer.
LLM: the brain the agent asks for advice.
RAG: the manual (runbooks, searched by meaning).
MCP server: the toolbox, it connects the agent to 3 tools, and through them to the log files, containers.json, and the Chroma database. It's a standard plug, so any other AI app could use the same tools.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent
    participant L as LLM (Ollama)
    participant M as MCP server
    U->>A: "My api keeps restarting"
    loop up to 8 rounds
        A->>L: conversation + tool list
        L-->>A: tool request or final answer
        A->>M: call the requested tool
        M-->>A: tool result
    end
    A-->>U: diagnosis, fix, sources, tools used
```

1. The agent sends the question and the tool list to the LLM.
2. The LLM asks for tools exposed by an **MCP server**: `check_container_status`, `read_logs`, `search_runbook`.
3. `search_runbook` queries a **ChromaDB** vector store built from runbooks (chunked and embedded locally).
4. A guardrail forces the agent to use all three tools before it may answer.
5. The answer comes with the tools used and the runbook sources.

## MCP tools

| Tool | What it does |
|---|---|
| `read_logs` | Last N lines of a service log (service name checked against an allowlist, size capped) |
| `check_container_status` | Status, exit code, restarts and OOM flag of a container |
| `search_runbook` | Semantic search over the runbooks, returns passages with their source file |

## Quick start

Requirements: [Ollama](https://ollama.com) and [Docker Desktop](https://www.docker.com/products/docker-desktop).

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
docker compose build
docker compose run --rm api python -m src.ingestion.ingest
docker compose up
```

Open http://localhost:8000/ui for the web UI, or http://localhost:8000/docs for the API.

Without Docker: create a Python 3.12 virtual environment, run `pip install -r requirements.txt`, copy `.env.example` to `.env`, run the ingestion, then `python -m uvicorn src.api.main:app --port 8000`.

## API

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "My api keeps restarting"}'
```

The response contains the `answer` and the list of `tools_used`. A `GET /health` endpoint is available for health checks.

## Project structure

```
src/
  ingestion/    load runbooks, chunk, embed, store in Chroma
  rag/          standalone RAG chain with citations
  mcp_server/   MCP server and its three tools
  agent/        tool-calling loop and guardrail
  api/          FastAPI app and Gradio UI
data/
  docs/         runbooks (one problem per file)
  sample_logs/  simulated logs and container status
tests/          unit tests, smoke tests, evaluation script
docs/           architecture diagram, devlog, evaluation results
```

## Limitations

- A 3B model sometimes picks the wrong tools or misses the root cause, so a guardrail in code compensates.
- The guardrail forces all three tools, even for off-topic questions.
- Each request starts a new MCP server process, which adds startup time.
- Responses take 30-90 seconds on CPU.

## License

MIT
