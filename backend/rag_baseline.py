import time
from dotenv import load_dotenv
from google import genai
from qdrant_client import QdrantClient

load_dotenv()

COLLECTION = "rag_baseline"
EMBED_MODEL = "gemini-embedding-2"
LLM_MODEL = "gemini-3.5-flash-lite"

gemini = genai.Client()
qdrant = QdrantClient(url="http://localhost:6333")


def ask_baseline(question: str, top_k: int = 3):
    t0 = time.time()
    q_vec = gemini.models.embed_content(
        model=EMBED_MODEL,
        contents=question,
    ).embeddings[0].values

    hits = qdrant.query_points(
        collection_name=COLLECTION,
        query=q_vec,
        limit=top_k,
    ).points

    context = "\n\n".join(
        f"[{h.payload['doc_id']} | Page {h.payload['page']}]\n{h.payload['text']}"
        for h in hits
    )

    prompt = (
        "Answer the user question using the context below.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}"
    )

    resp = gemini.models.generate_content(model=LLM_MODEL, contents=prompt)
    latency_ms = round((time.time() - t0) * 1000)

    return {
        "answer": resp.text.strip(),
        "sources": [
            {
                "doc_id": h.payload["doc_id"],
                "page": h.payload["page"],
                "role": h.payload["role"],
                "score": round(h.score, 4),
            }
            for h in hits
        ],
        "latency_ms": latency_ms,
    }


if __name__ == "__main__":
    print(ask_baseline("How many paid sick leaves do full-time employees receive per year?"))
