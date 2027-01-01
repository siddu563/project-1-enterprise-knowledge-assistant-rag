# Project #176: System Architecture & API Design

## 1. Request Flow
User -> React/TypeScript UI -> FastAPI (/query) -> Role Hierarchy Filter (Qdrant + BM25 Hybrid) -> Confidence/Abstention Gate -> Gemini 3.5 Flash-Lite (Cited Answer) -> Request Log

## 2. Role Hierarchy (RBAC)
- `public`: can read [`public`]
- `employee`: can read [`public`, `employee`]
- `manager`: can read [`public`, `employee`, `manager`]
- `admin`: can read [`public`, `employee`, `manager`, `admin`]

## 3. Core API Endpoints
- `GET /health` — Service & Qdrant connectivity check
- `POST /query` — Accepts `{ question, user_role, top_k }`, returns `{ answer, sources, abstained, latency_ms }`
- `POST /feedback` — Logs `{ query_id, rating, comment }` to local JSONL log
