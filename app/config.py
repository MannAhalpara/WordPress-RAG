import os

# Centralized Project Configuration with Environment Variable Overrides

WORDPRESS_API_URL = os.getenv(
    "WORDPRESS_API_URL",
    "http://wordpress-rag.local/wp-json/wp/v2/posts?per_page=100",
)

CHROMA_DIR = os.getenv("CHROMA_DIR", "data/chroma")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.2:3b")

TOP_K = int(os.getenv("TOP_K", "3"))
DISTANCE_THRESHOLD = float(os.getenv("DISTANCE_THRESHOLD", "0.40"))
MAX_CACHE_SIZE = int(os.getenv("MAX_CACHE_SIZE", "100"))
