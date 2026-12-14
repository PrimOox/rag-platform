"""Step 8 — ingestion: files -> S3 -> chunks -> embeddings -> S3 Vectors.

Usage: make ingest DIR=data/sample/acme TENANT=acme

Every vector is stored with metadata (tenant, source, chunk_id, text). The tenant is
what later lets the agent search only the documents of the user who is asking.
"""
import os
import sys
from pathlib import Path
from typing import Callable

import boto3
from dotenv import load_dotenv

from rag.chunking import Chunk, chunk_documents, load_documents
from rag.embeddings import embed

load_dotenv()
DOCS_BUCKET = os.getenv("DOCS_BUCKET", "rag-docs")
VECTOR_BUCKET = os.getenv("VECTOR_BUCKET", "rag-vectors")
INDEX = os.getenv("VECTOR_INDEX", "chunks")
BATCH = 100  # put_vectors accepts at most 500 vectors per call


def build_vector_records(chunks: list[Chunk], vectors: list[list[float]], tenant: str) -> list[dict]:
    """Pair each chunk with its vector in the shape put_vectors expects.

    YOUR TURN. For each (chunk, vector) pair, build:

        {
            "key": "<tenant>:<chunk_id>",          e.g. "acme:handbook.md#0"
            "data": {"float32": <the vector>},
            "metadata": {"tenant": ..., "source": ..., "chunk_id": ..., "text": ...},
        }

    Rules the tests check:
      - if len(chunks) != len(vectors): raise ValueError  (a mismatch would pair texts with the wrong meaning)
      - keys include the tenant, so two tenants can upload a file with the same name
    Hint: zip(chunks, vectors) walks both lists together.
    """
    raise NotImplementedError("step 8: implement build_vector_records")


def batched(items: list, size: int) -> list[list]:
    """[1..250] with size 100 -> three lists: 100, 100, 50."""
    return [items[i : i + size] for i in range(0, len(items), size)]


def ingest_folder(
    folder: str | Path,
    tenant: str,
    s3=None,
    s3vectors=None,
    embed_fn: Callable[[list[str]], list[list[float]]] = embed,
) -> int:
    """Run the whole pipeline for one folder. Returns how many chunks were stored.

    s3, s3vectors and embed_fn can be swapped by fakes in tests, so the logic is tested
    without Floci or Ollama running (dependency injection).
    """
    endpoint = os.getenv("AWS_ENDPOINT_URL")
    s3 = s3 or boto3.client("s3", endpoint_url=endpoint)
    s3vectors = s3vectors or boto3.client("s3vectors", endpoint_url=endpoint)

    docs = load_documents(folder)
    for name, text in docs:                                   # 1. keep the original file
        s3.put_object(Bucket=DOCS_BUCKET, Key=f"{tenant}/{name}", Body=text.encode("utf-8"))

    chunks = chunk_documents(docs)                            # 2. split
    vectors = embed_fn([c.text for c in chunks])              # 3. text -> vectors
    records = build_vector_records(chunks, vectors, tenant)   # 4. vector + metadata

    for batch in batched(records, BATCH):                     # 5. store
        s3vectors.put_vectors(vectorBucketName=VECTOR_BUCKET, indexName=INDEX, vectors=batch)
    return len(records)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python -m rag.ingest <folder> <tenant>")
    folder, tenant = sys.argv[1], sys.argv[2]
    n = ingest_folder(folder, tenant)
    print(f"Stored {n} chunks from {folder} for tenant '{tenant}'.")
