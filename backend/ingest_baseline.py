import json
import re
import uuid
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
META_PATH = ROOT / "data" / "metadata" / "metadata.json"
RAW_DIR = ROOT / "data" / "raw"
COLLECTION = "rag_baseline"
EMBED_MODEL = "gemini-embedding-2"

gemini = genai.Client()
qdrant = QdrantClient(url="http://localhost:6333")


def split_pages(text: str):
    parts = re.split(r"## Page\s+(\d+)", text)
    if len(parts) < 3:
        return [(1, text.strip())]
    pages = []
    for i in range(1, len(parts), 2):
        pages.append((int(parts[i]), parts[i + 1].strip()))
    return pages


def main():
    metadata = json.loads(META_PATH.read_text(encoding="utf-8"))
    points = []

    for doc in metadata:
        text = (RAW_DIR / doc["filename"]).read_text(encoding="utf-8")
        for page_num, page_text in split_pages(text):
            if not page_text:
                continue
            emb = gemini.models.embed_content(
                model=EMBED_MODEL,
                contents=page_text,
            ).embeddings[0].values
            points.append(
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=emb,
                    payload={
                        "doc_id": doc["doc_id"],
                        "title": doc["title"],
                        "role": doc["role"],
                        "page": page_num,
                        "text": page_text,
                    },
                )
            )

    vector_size = len(points[0].vector)
    if qdrant.collection_exists(COLLECTION):
        qdrant.delete_collection(COLLECTION)

    qdrant.create_collection(
        collection_name=COLLECTION,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )
    qdrant.upsert(collection_name=COLLECTION, points=points)
    print(f"Indexed {len(points)} chunks into '{COLLECTION}' (vector size: {vector_size})")


if __name__ == "__main__":
    main()
