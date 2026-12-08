"""Step 1 checkpoint: confirms local AWS (Floci) and the local models (Ollama) work.

Run with `make check`. Every line should end in OK.
"""
import os
import sys
import uuid

import boto3
import requests
from dotenv import load_dotenv

load_dotenv()
ENDPOINT = os.getenv("AWS_ENDPOINT_URL", "http://localhost:4566")
OLLAMA = os.getenv("OLLAMA_URL", "http://localhost:11434")
LLM = os.getenv("LLM_MODEL", "qwen3:8b")
EMBED = os.getenv("EMBED_MODEL", "nomic-embed-text")

failed = False


def step(name, fn, hint):
    global failed
    try:
        detail = fn()
        print(f"  OK    {name}{f' ({detail})' if detail else ''}")
    except Exception as e:  # show the cause and what to try, never a stack trace
        failed = True
        print(f"  FAIL  {name}\n        {type(e).__name__}: {str(e)[:160]}\n        Try: {hint}")


def s3_roundtrip():
    s3 = boto3.client("s3", endpoint_url=ENDPOINT)
    bucket = f"check-{uuid.uuid4().hex[:8]}"
    s3.create_bucket(Bucket=bucket)
    s3.put_object(Bucket=bucket, Key="hello.txt", Body=b"hello from floci")
    body = s3.get_object(Bucket=bucket, Key="hello.txt")["Body"].read().decode()
    s3.delete_object(Bucket=bucket, Key="hello.txt")
    s3.delete_bucket(Bucket=bucket)
    assert body == "hello from floci", body
    return "created, wrote, read and deleted a bucket"


def s3vectors_ready():
    sv = boto3.client("s3vectors", endpoint_url=ENDPOINT)
    sv.list_vector_buckets()
    return "S3 Vectors API answers"


def ollama_models():
    tags = requests.get(f"{OLLAMA}/api/tags", timeout=5).json()
    have = {m["name"] for m in tags.get("models", [])}
    missing = [m for m in (LLM, EMBED) if m not in have and f"{m}:latest" not in have]
    if missing:
        raise RuntimeError(f"missing models: {', '.join(missing)}")
    return f"{LLM} and {EMBED} installed"


def ollama_embed():
    r = requests.post(f"{OLLAMA}/api/embed", json={"model": EMBED, "input": "hello"}, timeout=120)
    r.raise_for_status()
    return f"vector with {len(r.json()['embeddings'][0])} dimensions"


def ollama_chat():
    r = requests.post(
        f"{OLLAMA}/api/chat",
        json={"model": LLM, "stream": False, "think": False,
              "messages": [{"role": "user", "content": "Reply with exactly one word: ready"}]},
        timeout=300,
    )
    r.raise_for_status()
    return "model said: " + r.json()["message"]["content"].strip()[:40]


print(f"Local AWS at {ENDPOINT}")
step("S3 on Floci", s3_roundtrip, "make up, then wait 5 seconds; `docker ps` should list floci")
step("S3 Vectors on Floci", s3vectors_ready, "if S3 failed too, fix that first; otherwise update boto3 with make setup")
print(f"Ollama at {OLLAMA}")
step("Models downloaded", ollama_models, "start Ollama (`ollama serve` in another terminal), then make models")
step("Embedding model", ollama_embed, "fix the line above first")
step("Chat model", ollama_chat, "fix the lines above first; if only this fails, the first call can be slow, so run make check again")

print("\nAll good. Step 1 is done." if not failed else "\nFix the FAIL lines above and run make check again.")
sys.exit(1 if failed else 0)
