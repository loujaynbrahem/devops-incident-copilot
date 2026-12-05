from src.ingestion.ingest import get_store

store = get_store()
query = "My nginx container keeps restarting, what should I check?"
results = store.similarity_search(query, k=3)

for r in results:
    print("SOURCE:", r.metadata["source"], "| chunk", r.metadata["chunk_id"])
    print(r.page_content[:200].replace("\n", " "))
    print("---")
