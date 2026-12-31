# Project #176: Enterprise Knowledge Assistant Using RAG — Problem Brief

## 1. Operating Domain & Users
- **Domain:** Internal IT Support & HR Policy Knowledge Base (20–30 curated documents)
- **User Roles:**
  - `public`: General company overview, office hours, holidays
  - `employee`: Leave policies, IT helpdesk SOPs, expense rules, onboarding
  - `manager`: Compensation bands, executive budget guidelines, disciplinary SOPs
  - `admin`: Full access + document ingestion & re-indexing permissions

## 2. Measurable Success Criteria (Targets)
- **Citation Accuracy:** >= 90% of factual claims cite the exact `doc_id` and `page` number
- **Abstention Accuracy:** >= 90% refusal rate on unanswerable queries (no hallucination)
- **RBAC Compliance:** 0 restricted chunks leaked to unauthorized roles (e.g., `employee` querying `manager` docs)
- **Latency (p95):** < 4 seconds per query on local setup

## 3. Privacy & Scope Boundaries
- No real personal data (PII); all corpus documents are synthetic/public enterprise policies.
- Role-based metadata filtering MUST occur at retrieval time inside Qdrant, never only in the LLM prompt.
