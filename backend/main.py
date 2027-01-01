import json
import time
import uuid
from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from rag_baseline import ask_baseline

ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
QUERY_LOG = LOG_DIR / "queries.jsonl"
FEEDBACK_LOG = LOG_DIR / "feedback.jsonl"

app = FastAPI(title="Enterprise Knowledge Assistant (RAG)", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UserRole = Literal["public", "employee", "manager", "admin"]


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=2)
    user_role: UserRole = "employee"
    top_k: int = Field(default=3, ge=1, le=10)


class FeedbackRequest(BaseModel):
    query_id: str
    rating: Literal["up", "down"]
    comment: str | None = None


@app.get("/health")
def health():
    return {"status": "ok", "service": "rag-assistant", "stage": "week3-api"}


@app.post("/query")
def query(req: QueryRequest):
    query_id = str(uuid.uuid4())
    result = ask_baseline(req.question, top_k=req.top_k)

    record = {
        "query_id": query_id,
        "timestamp": int(time.time()),
        "user_role": req.user_role,
        "question": req.question,
        "sources": [s["doc_id"] for s in result["sources"]],
        "latency_ms": result["latency_ms"],
    }
    with QUERY_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    return {"query_id": query_id, "user_role": req.user_role, **result}


@app.post("/feedback")
def feedback(req: FeedbackRequest):
    with FEEDBACK_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(req.model_dump()) + "\n")
    return {"status": "recorded", "query_id": req.query_id}
