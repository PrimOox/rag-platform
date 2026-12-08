# Notes

What I learned and what went wrong, step by step.

## Step 5 — Watching retrieval fail

**Setup:** 5 short passages from the Trino security docs (LDAP, default security, file-based access control), embedded with `nomic-embed-text`, top-2 by cosine similarity, answered by `qwen3:8b`.

### 1. A question the documents cannot answer

- Question: *"How does Trino manage secrets?"*
- None of the 5 passages mentions secrets, so retrieval still returned the two "closest" passages (both about security in general).
- The model answered that the context does not contain the answer instead of inventing one.
- **Lesson:** retrieval always returns *something*, even when nothing is relevant. The prompt rule "answer only from the context, otherwise say so" is what prevents a confident wrong answer. A production system should also use a minimum similarity score, so irrelevant chunks never reach the model.

### 2. A short, vague passage beat the most relevant one

- The most relevant passage was the long one about LDAP: it talks about *username, password* and *credentials*, which is close to "secrets".
- It did not come first. A one-line passage ("LDAP-related configuration changes are made on the coordinator") scored higher (0.649).
- **Why:** an embedding is one vector for the whole text. A long passage covering several ideas becomes an "average" of them, so its vector is less similar to any single question. A short passage that shares words with the question (Trino, LDAP, configuration) can win even though it says almost nothing.
- **Lesson:** chunk size matters. Chunks should be small enough to be about one idea, but big enough to carry the answer — this is what step 7 (chunking) is about.

### 3. Task prefixes for the embedding model

- `nomic-embed-text` was trained to receive `search_document: ` before documents and `search_query: ` before questions.
- Without prefixes: the short, vague LDAP line came first (0.649) and the long LDAP passage, the most relevant one, was not even in the top 2.
- With prefixes: the long LDAP passage, the one that mentions username, password and credentials, came first (0.689). The vague one-line passage left the top 2.
- The answer stayed the same ("the context does not contain the answer"), which is correct: none of the passages is about secrets.
- **Lesson:** two words in front of each text fixed the ranking. Each embedding model has its own usage rules, and reading the model card is part of the job. In this project, every call to the embedding model must add the right prefix.
