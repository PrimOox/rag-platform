"""Embeddings with Ollama, using the prefixes nomic-embed-text was trained with (lesson from step 5)."""
import os

import requests
from dotenv import load_dotenv

load_dotenv()
OLLAMA = os.getenv("OLLAMA_URL", "http://localhost:11434")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
PREFIX = {"document": "search_document: ", "query": "search_query: "}


def embed(texts: list[str], kind: str = "document") -> list[list[float]]:
    """One vector per text. kind="document" when storing, kind="query" when searching."""
    if not texts:
        return []
    r = requests.post(
        f"{OLLAMA}/api/embed",
        json={"model": EMBED_MODEL, "input": [PREFIX[kind] + t for t in texts]},
        timeout=300,
    )
    r.raise_for_status()
    return r.json()["embeddings"]
