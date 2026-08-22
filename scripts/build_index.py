#!/usr/bin/env python3
"""Script to build or rebuild the Chroma vector index from WordPress REST API posts."""

import os
import sys

# Ensure root project directory is in python path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.indexing import run_pipeline


def main():
    print("Building Chroma vector index from WordPress REST API...")
    docs, chunks, vector_store = run_pipeline()
    print(
        f"Successfully indexed {len(docs)} documents ({len(chunks)} chunks) using nomic-embed-text."
    )


if __name__ == "__main__":
    main()
