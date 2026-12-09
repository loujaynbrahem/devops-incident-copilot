Day 1: repo setup, local LLM with Ollama, architecture diagram, README skeleton.
Day 2: 8 runbooks, chunking (800/100), nomic-embed-text embeddings, Chroma store, retrieval test.
Day 3: RAG pipeline (retrieve top 3 chunks, numbered context in the prompt, answer with [1] [2] citations), temperature 0, out-of-scope questions answer 'I don't know'. Sources built from metadata in code, not by the LLM.
Day 4: MCP server (FastMCP, stdio) with 3 tools, simulated incident data, input validation, tested with a Python MCP client. Pinned mcp<2.
Day 5: agent with tool-calling loop over MCP tools, max 6 rounds, tool trace returned with the answer. Observed: (write one line on what the small model got right or wrong).
"Day 6: FastAPI (/ask, /health), Gradio UI mounted at /ui, Dockerfile and compose, Ollama reached through host.docker.internal."
