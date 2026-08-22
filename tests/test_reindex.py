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
    print("--- Starting Re-index Endpoint Test ---")

    print("Testing POST /reindex...")
    resp = client.post("/reindex")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"

    data = resp.json()
    assert data.get("status") == "success", f"Expected 'success', got {data.get('status')}"
    assert data.get("documents") == 5, f"Expected 5 documents, got {data.get('documents')}"
    assert data.get("chunks") == 5, f"Expected 5 chunks, got {data.get('chunks')}"

    print(f"  [PASS] Status: {data.get('status')}")
    print(f"  [PASS] Indexed Documents: {data.get('documents')}")
    print(f"  [PASS] Indexed Chunks: {data.get('chunks')}")

    # Verify vector index remains usable after re-indexing
    resp_ask = client.post(
        "/ask", json={"question": "What is the warranty on the UltraBlend 3000?"}
    )
    assert resp_ask.status_code == 200, "Query failed after re-indexing"
    assert "2-year" in resp_ask.json()["answer"].lower(), "Vector store unusable after re-indexing"
    print("  [PASS] Verified Chroma index usable post re-indexing")

    print("\n===================================")
    print("Re-index test: PASS")


if __name__ == "__main__":
    main()
