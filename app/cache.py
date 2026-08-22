from collections import OrderedDict
import re
from typing import Any, Optional
from app.config import MAX_CACHE_SIZE


class SimpleQuestionCache:
    """In-memory LRU cache for question-answering results."""

    def __init__(self, max_size: int = MAX_CACHE_SIZE):
        self.max_size = max_size
        self.cache: OrderedDict[str, dict[str, Any]] = OrderedDict()

    @staticmethod
    def normalize_key(query: str) -> str:
        if not query:
            return ""
        return re.sub(r"\s+", " ", query.strip()).lower()

    def get(self, query: str) -> Optional[dict[str, Any]]:
        key = self.normalize_key(query)
        if not key or key not in self.cache:
            return None
        # Move key to end (most recently used)
        self.cache.move_to_end(key)
        return self.cache[key]

    def set(self, query: str, result: dict[str, Any]) -> None:
        key = self.normalize_key(query)
        if not key:
            return
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = result
        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)

    def clear(self) -> None:
        self.cache.clear()

    def size(self) -> int:
        return len(self.cache)


# Global singleton instance for application use
query_cache = SimpleQuestionCache()
