import os
import sys

# Ensure root project directory is in sys.path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.cache import SimpleQuestionCache, query_cache


def main():
    print("--- Starting Question Cache Test ---")

    cache = SimpleQuestionCache(max_size=3)
    cache.clear()

    # 1. Test empty get
    assert cache.get("What is the warranty?") is None, "Empty cache should return None"
    print("  [PASS] Cache miss on empty store")

    # 2. Test set & get
    mock_result = {"answer": "2-year warranty", "sources": []}
    cache.set("   What is the warranty?   ", mock_result)
    assert cache.size() == 1, f"Expected size 1, got {cache.size()}"

    # Normalized lookup (case-insensitive & trimmed)
    retrieved = cache.get("what is the WARRANTY?")
    assert retrieved == mock_result, f"Cached response mismatch: {retrieved}"
    print("  [PASS] Cache hit on normalized question key")

    # 3. Test LRU capacity eviction
    cache.set("q1", {"answer": "a1"})
    cache.set("q2", {"answer": "a2"})
    cache.set("q3", {"answer": "a3"})
    # Size should be max 3 (evicted earliest 'what is the warranty?')
    assert cache.size() == 3, f"Expected max size 3, got {cache.size()}"
    assert cache.get("what is the warranty?") is None, "Earliest key should be evicted"
    print("  [PASS] LRU capacity eviction working properly")

    # 4. Test clear
    cache.clear()
    assert cache.size() == 0, "Cache should be empty after clear"
    print("  [PASS] Cache clear working properly")

    print("\n===================================")
    print("Cache test: PASS")


if __name__ == "__main__":
    main()
