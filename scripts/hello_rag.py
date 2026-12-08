"""RAG in ~60 lines, with nothing but Python and Ollama.

RAG = Retrieval-Augmented Generation:
  1. turn each document into a vector (embedding) that captures its meaning
  2. turn the question into a vector too
  3. retrieve the documents whose vectors are closest to the question's
  4. give only those documents to the LLM as context, and ask it to answer from them

Run with `make hello-rag`, or `make hello-rag Q="your question"`.
Later steps replace the Python list with S3 Vectors, and this script with an API.
"""
import math
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()
OLLAMA = os.getenv("OLLAMA_URL", "http://localhost:11434")
LLM = os.getenv("LLM_MODEL", "qwen3:8b")
EMBED = os.getenv("EMBED_MODEL", "nomic-embed-text")

# A tiny knowledge base: an invented company's internal policies.
DOCS = [
    "Trino can be configured to enable frontend LDAP authentication over HTTPS for clients, such as the Trino CLI, or the JDBC and ODBC drivers. At present, only simple LDAP authentication mechanism involving username and password is supported. The Trino client sends a username and password to the coordinator, and the coordinator validates these credentials using an external LDAP service.",
    "To enable LDAP authentication for Trino, LDAP-related configuration changes are made on the Trino coordinator.",
    "Trino runs with no security by default. This allows you to connect to the server using URLs that specify the HTTP protocol when using the Trino CLI, the Web UI, or other clients.",
    "To secure access to data in your cluster, you can implement file-based access control where access to data and operations is defined by rules declared in manually-configured JSON files.",
    "There are two types of file-based access control:\nSystem-level access control uses the access control plugin with a single JSON file that specifies authorization rules for the whole cluster.\nCatalog-level access control uses individual JSON files for each catalog for granular control over the data in that catalog, including column-level authorization.\n"
]


def embed(texts):
    r = requests.post(f"{OLLAMA}/api/embed", json={"model": EMBED, "input": texts}, timeout=120)
    r.raise_for_status()
    return r.json()["embeddings"]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


question = os.getenv("Q") or (sys.argv[1] if len(sys.argv) > 1 else "Can I deploy to production on December 28?")

doc_vectors = embed(["search_document: " + d for d in DOCS])    # 1. documents -> vectors
q_vector = embed(["search_query: " + question])[0]              # 2. question -> vector
ranked = sorted(zip(DOCS, doc_vectors), key=lambda d: cosine(q_vector, d[1]), reverse=True)
context = [doc for doc, _ in ranked[:2]]                        # 3. keep the 2 closest documents

print(f"Question: {question}\n\nRetrieved context:")
for doc, vec in ranked[:2]:
    print(f"  {cosine(q_vector, vec):.3f}  {doc}")

prompt = (                                       # 4. answer only from the context
    "Answer the question using only the context. If the context does not contain the answer, say so.\n\n"
    "Context:\n- " + "\n- ".join(context) + f"\n\nQuestion: {question}"
)
r = requests.post(
    f"{OLLAMA}/api/chat",
    json={"model": LLM, "stream": False, "think": False, "messages": [{"role": "user", "content": prompt}]},
    timeout=300,
)
r.raise_for_status()
print("\nAnswer:\n" + r.json()["message"]["content"].strip())
