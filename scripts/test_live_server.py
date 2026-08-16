"""Live API verification and demonstration script."""

import sys
import time
import httpx
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))


def run_live_tests():
    print("=" * 75)
    print("       EDUASSIST AI - LIVE REST API END-TO-END VERIFICATION")
    print("=" * 75)

    base_url = "http://127.0.0.1:8000"
    client = httpx.Client(base_url=base_url, timeout=30.0)

    # 1. Test Health
    print("\n[1] Testing GET /health ...")
    r = client.get("/health")
    print(f"Status Code: {r.status_code}")
    print(f"Payload    : {r.json()}")
    assert r.status_code == 200
    assert r.json()["faiss_index_ready"] is True

    # 2. Test Documents Catalog
    print("\n[2] Testing GET /api/documents ...")
    r = client.get("/api/documents")
    print(f"Status Code: {r.status_code}")
    docs_data = r.json()
    print(f"Total Docs : {docs_data['total_documents']}")
    for d in docs_data["documents"]:
        print(f"  - {d['document_name']:<35} ({d['file_type'].upper()}) : {d['total_chunks']} chunks")
    assert r.status_code == 200

    # 3. Test Queries
    queries = [
        ("Attendance Rule", "What is the minimum attendance requirement to appear for exams?"),
        ("Placement Policy", "Explain the One Student One Offer placement policy and dream offers."),
        ("Exam Hall Prohibitions", "What items are strictly prohibited inside the examination hall?"),
        ("Hostel & Library Hours", "What are the hostel curfew timings and library operating hours?"),
        ("Agent Tool: List Docs", "What documents are available in the knowledge base?"),
        ("Agent Tool: Summarize", "Summarize examination_guidelines.txt"),
        ("Negative Test (Unknown)", "What is the university policy on bringing pet dragons to class?")
    ]

    for title, q in queries:
        print("\n" + "-" * 75)
        print(f"[*] Query Test: {title}")
        print(f"Prompt     : '{q}'")
        start = time.perf_counter()
        r = client.post("/api/query", json={"query": q, "top_k": 4})
        elapsed = (time.perf_counter() - start) * 1000
        assert r.status_code == 200
        res = r.json()
        print(f"Status     : HTTP {r.status_code} ({elapsed:.1f}ms client latency / {res['latency_ms']}ms server)")
        print(f"Tool Used  : {res['tool_used']} (Intent: {res['intent']})")
        print(f"Provider   : {res['provider']}")
        print(f"Sources    : {res['sources']}")
        print("Answer     :\n" + res["answer"])

    # 4. Test Validation Rejections
    print("\n" + "=" * 75)
    print("[4] Testing Input Validation...")
    # Empty query
    r = client.post("/api/query", json={"query": "   "})
    print(f"Empty Query Response -> HTTP {r.status_code} (Expected 422)")
    assert r.status_code == 422

    # Super long query
    r = client.post("/api/query", json={"query": "a" * 1050})
    print(f"Long Query Response  -> HTTP {r.status_code} (Expected 422)")
    assert r.status_code == 422

    print("\n[OK] ALL LIVE API VERIFICATION TESTS PASSED SUCCESSFULLY!\n")


if __name__ == "__main__":
    run_live_tests()
