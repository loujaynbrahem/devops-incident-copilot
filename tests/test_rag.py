from src.rag.rag import answer
questions = [
    "My nginx container keeps restarting, what should I check?",
    "The server says no space left on device. What now?",
    "What is the capital of France?",
]

for q in questions:
    result = answer(q)
    print("Q:", q)
    print("A:", result["answer"])
    print("SOURCES:", result["sources"])
    print("=" * 60)
