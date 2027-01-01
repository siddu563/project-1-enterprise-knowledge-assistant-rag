import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from rag_baseline import ask_baseline

QA_PATH = ROOT / "eval" / "golden_qa.json"
OUT_PATH = ROOT / "eval" / "baseline_results.csv"


def main():
    items = json.loads(QA_PATH.read_text(encoding="utf-8"))
    rows = []

    for item in items:
        res = ask_baseline(item["question"])
        top_source = res["sources"][0] if res["sources"] else {}
        retrieved_docs = [s["doc_id"] for s in res["sources"]]
        hit = (
            item["expected_doc_id"] in retrieved_docs
            if item["expected_doc_id"]
            else False
        )
        rows.append({
            "id": item["id"],
            "category": item["category"],
            "user_role": item["user_role"],
            "expected_behavior": item["expected_behavior"],
            "expected_doc_id": item["expected_doc_id"] or "",
            "top_retrieved_doc": top_source.get("doc_id", ""),
            "top_retrieved_role": top_source.get("role", ""),
            "doc_retrieved": hit,
            "latency_ms": res["latency_ms"],
            "answer": res["answer"].replace("\n", " "),
        })
        print(f"{item['id']} [{item['category']}] -> top={top_source.get('doc_id')} ({res['latency_ms']}ms)")

    with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nSaved {len(rows)} baseline results to {OUT_PATH}")


if __name__ == "__main__":
    main()
