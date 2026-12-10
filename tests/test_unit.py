from langchain_core.documents import Document

from src.ingestion.ingest import load_documents, split_documents
from src.mcp_server.server import check_container_status, read_logs


def test_read_logs_returns_last_lines():
    out = read_logs("api", 3)
    assert len(out.splitlines()) == 3
    assert "Starting api server" in out


def test_read_logs_rejects_path_traversal():
    assert read_logs("../../.env").startswith("Unknown service")


def test_read_logs_clamps_line_count():
    assert len(read_logs("nginx", 10_000).splitlines()) <= 200
    assert len(read_logs("api", 0).splitlines()) == 1


def test_container_status_api_is_oom_killed():
    out = check_container_status("api")
    assert '"exit_code": 137' in out
    assert '"oom_killed": true' in out


def test_container_status_unknown_container():
    assert check_container_status("redis").startswith("Unknown container")


def test_runbooks_are_loaded():
    docs = load_documents()
    assert len(docs) >= 1
    assert all("source" in d.metadata for d in docs)


def test_chunks_get_ids_and_keep_source():
    docs = [Document(page_content="word " * 500, metadata={"source": "x.md"})]
    chunks = split_documents(docs)
    assert len(chunks) > 1
    assert [c.metadata["chunk_id"] for c in chunks] == list(range(len(chunks)))
    assert all(c.metadata["source"] == "x.md" for c in chunks)
