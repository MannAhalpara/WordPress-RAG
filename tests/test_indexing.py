import os
import sys
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# Ensure project root is in sys.path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.indexing import CHROMA_DIR, EMBEDDING_MODEL, run_pipeline


def main():
    print("--- Starting Indexing Test ---")

    # Step 1-6: Ingest, clean, split, embed, and store
    documents, chunks, vector_store = run_pipeline()

    print(f"Number of WordPress documents: {len(documents)}")
    print(f"Number of chunks: {len(chunks)}")
    print(f"Embedding model used: {EMBEDDING_MODEL}")
    print(f"Chroma persistence directory: {CHROMA_DIR}")

    # Step 7: Reopen / load the persisted Chroma store
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    reloaded_store = Chroma(
        persist_directory=CHROMA_DIR, embedding_function=embeddings
    )

    # Step 8: Verify chunks exist in persisted store
    stored_count = reloaded_store._collection.count()
    print(f"Count of vectors in reloaded Chroma store: {stored_count}")

    if stored_count == 0:
        print("[FAIL] Chroma store is empty!")
        print("Indexing test: FAIL")
        sys.exit(1)

    # Step 9: Verify collection metric is set to cosine
    collection_meta = reloaded_store._collection.metadata or {}
    space_metric = collection_meta.get("hnsw:space")
    print(f"Collection metric (hnsw:space): {space_metric}")
    if space_metric != "cosine":
        print(f"[FAIL] Expected 'cosine' space metric, got '{space_metric}'!")
        print("Indexing test: FAIL")
        sys.exit(1)
    print("[PASS] Verified collection metric is explicitly set to 'cosine'.")

    # Step 10: Retrieve a sample chunk and print metadata
    sample_results = reloaded_store.similarity_search("manual", k=1)
    if not sample_results:
        # Fallback to get any entry if similarity search returns empty
        raw_data = reloaded_store.get(limit=1, include=["documents", "metadatas"])
        sample_content = raw_data["documents"][0] if raw_data["documents"] else ""
        sample_meta = raw_data["metadatas"][0] if raw_data["metadatas"] else {}
    else:
        sample_content = sample_results[0].page_content
        sample_meta = sample_results[0].metadata

    print("\n--- Sample Chunk ---")
    print(f"Content: {sample_content}")
    print(f"Metadata: {sample_meta}\n")

    # Step 11: Verify required metadata fields
    required_fields = ["post_id", "source_title", "url", "passage_id"]
    missing_fields = [
        field for field in required_fields if field not in sample_meta
    ]

    if missing_fields:
        print(f"[FAIL] Missing required metadata fields: {missing_fields}")
        print("Indexing test: FAIL")
        sys.exit(1)

    for field in required_fields:
        print(f"[PASS] Metadata field present: '{field}' = {sample_meta[field]}")

    print("\n===================================")
    print("Indexing test: PASS")


if __name__ == "__main__":
    main()
