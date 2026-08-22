import os
import sys
from fastapi.testclient import TestClient

# Ensure root project directory is in sys.path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.api import app

client = TestClient(app)


def main():
    print("--- Starting FastAPI API Test ---")

    # 1. Test GET /health
    print("Testing GET /health...")
    resp_health = client.get("/health")
    assert resp_health.status_code == 200, f"Expected 200, got {resp_health.status_code}"
    data_health = resp_health.json()
    assert data_health.get("status") == "ok", f"Expected status 'ok', got {data_health}"
    print("  [PASS] GET /health returned status: ok")

    # 2. Test POST /ask with invalid empty question
    print("Testing POST /ask with empty question...")
    resp_empty = client.post("/ask", json={"question": "   "})
    assert resp_empty.status_code == 400, f"Expected 400, got {resp_empty.status_code}"
    print("  [PASS] POST /ask with empty question correctly returned 400 Bad Request")

    # 3. Test POST /ask with valid in-domain question
    print("Testing POST /ask with valid question...")
    resp_ask = client.post(
        "/ask", json={"question": "What is the warranty on the UltraBlend 3000?"}
    )
    assert resp_ask.status_code == 200, f"Expected 200, got {resp_ask.status_code}"
    data_ask = resp_ask.json()

    assert "answer" in data_ask, "Response missing 'answer' key"
    assert "sources" in data_ask, "Response missing 'sources' key"
    assert "retrieved" in data_ask, "Response missing 'retrieved' key"

    answer = data_ask["answer"]
    sources = data_ask["sources"]

    assert "2-year" in answer.lower() or "warranty" in answer.lower(), "Answer missing expected keywords"
    assert len(sources) > 0, "Sources should not be empty"
    print(f"  [PASS] Answer: {answer}")
    print(f"  [PASS] Sources: {sources}")

    print("\n===================================")
    print("API test: PASS")


if __name__ == "__main__":
    main()
