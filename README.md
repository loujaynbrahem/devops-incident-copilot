# DevOps Incident Copilot

> An AI agent (RAG + MCP + local LLM) that helps diagnose infrastructure incidents.

## Problem

When a service breaks, engineers lose time searching docs, reading logs, and
checking container status. This project puts all three in one assistant.

## Features (planned)

- Answers DevOps questions with sources (RAG over Docker/Kubernetes/Linux docs)
- Reads logs and checks container status through MCP tools
- Agent that decides which tool to use for each question
- REST API with FastAPI and a simple web UI
- Runs fully local with Ollama, no API key needed

## Architecture

![architecture](docs/architecture.png)

## Tech stack

Python, Ollama (llama3.2), LangChain, ChromaDB, MCP, FastAPI, Docker

## Setup

Coming soon.

## Limitations

- Small local models can make mistakes when choosing tools
- Responses can take 10-30 seconds without a GPU
- Logs are simulated for the demo
