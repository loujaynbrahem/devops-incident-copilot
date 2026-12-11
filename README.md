# DevOps Incident Copilot

> An AI agent (RAG + MCP + local LLM) that diagnoses infrastructure incidents by reading logs, checking container status, and searching runbooks. It runs fully local, with no API key.

## Problem

When a service breaks, engineers lose time switching between logs, container status, and documentation. This agent does the investigation and answers with a diagnosis, a fix, and its sources.

## How it works

![architecture](docs/architecture.png)

1. The agent receives a question and asks the LLM what to do next.
2. The LLM requests tools exposed by an **MCP server**: `check_container_status`, `read_logs`, `search_runbook`.
3. `search_runbook` queries a **ChromaDB** vector store built from runbooks (chunked and embedded locally).
4. A guardrail forces the agent to use all three tools before it can answer.
5. The answer comes with the tools used and the runbook sources.

## MCP tools

| Tool | What it does |
|---|---|
| `read_logs` | Last N lines of a service log (input validated, size capped) |
| `check_container_status` | Status, exit code and OOM flag of a container |
| `search_runbook` | Semantic search over the runbooks, with sources |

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

## API

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "My api keeps restarting"}'
```

## Tech stack

Python, Ollama (llama3.2, nomic-embed-text), LangChain, ChromaDB, MCP (FastMCP), FastAPI, Gradio, Docker

## Limitations

- Logs and container data are simulated for the demo.
- The guardrail forces all three tools, even for off-topic questions.
- Responses take 30-90 seconds without a GPU.



## Status

Work in progress: evaluation results, CI, and a demo GIF are coming next.
