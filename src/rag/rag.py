import os
from dotenv import load_dotenv
from openai import OpenAI
from src.ingestion.ingest import get_store

load_dotenv()

client = OpenAI(base_url=os.getenv("LLM_BASE_URL"), api_key=os.getenv("LLM_API_KEY"))
MODEL = os.getenv("MODEL_NAME")

SYSTEM_PROMPT = """You are a DevOps incident assistant.
Answer ONLY using the context provided.
After each claim, cite the source number like [1] or [2].
If the context does not contain the answer, say "I don't know based on the available runbooks."
Keep the answer short, with numbered steps when relevant."""


def retrieve(question, k=3):
    return get_store().similarity_search(question, k=k)


def format_context(chunks):
    return "\n\n".join(
        f"[{i}] (source: {c.metadata['source']})\n{c.page_content}"
        for i, c in enumerate(chunks, start=1)
    )


def answer(question, k=3):
    chunks = retrieve(question, k)
    context = format_context(chunks)
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    sources = [
        {"id": i, "source": c.metadata["source"], "chunk_id": c.metadata["chunk_id"]}
        for i, c in enumerate(chunks, start=1)
    ]
    return {"answer": response.choices[0].message.content, "sources": sources}
