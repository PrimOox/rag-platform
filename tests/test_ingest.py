import pytest

from rag.chunking import Chunk
from rag.ingest import batched, build_vector_records, ingest_folder

CHUNKS = [
    Chunk(source="handbook.md", chunk_id="handbook.md#0", text="Vacation needs 30 days notice."),
    Chunk(source="handbook.md", chunk_id="handbook.md#1", text="On-call gives one extra day off."),
]
VECTORS = [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]


def test_one_record_per_chunk_in_the_put_vectors_shape():
    records = build_vector_records(CHUNKS, VECTORS, "acme")
    assert len(records) == 2
    first = records[0]
    assert first["key"] == "acme:handbook.md#0"
    assert first["data"] == {"float32": [0.1, 0.2, 0.3]}
    assert first["metadata"] == {
        "tenant": "acme",
        "source": "handbook.md",
        "chunk_id": "handbook.md#0",
        "text": "Vacation needs 30 days notice.",
    }


def test_same_file_in_two_tenants_gets_different_keys():
    a = build_vector_records(CHUNKS, VECTORS, "acme")
    b = build_vector_records(CHUNKS, VECTORS, "globex")
    assert {r["key"] for r in a}.isdisjoint({r["key"] for r in b})


def test_mismatch_between_chunks_and_vectors_is_an_error():
    with pytest.raises(ValueError):
        build_vector_records(CHUNKS, VECTORS[:1], "acme")


def test_batched_splits_in_groups():
    assert [len(b) for b in batched(list(range(250)), 100)] == [100, 100, 50]


class FakeS3:
    def __init__(self):
        self.objects = {}

    def put_object(self, Bucket, Key, Body):
        self.objects[(Bucket, Key)] = Body


class FakeS3Vectors:
    def __init__(self):
        self.calls = []

    def put_vectors(self, vectorBucketName, indexName, vectors):
        self.calls.append((vectorBucketName, indexName, vectors))


def test_ingest_folder_end_to_end_with_fakes(tmp_path):
    (tmp_path / "a.md").write_text("word " * 400)   # ~2000 chars -> several chunks
    (tmp_path / "b.txt").write_text("short note")
    s3, sv = FakeS3(), FakeS3Vectors()

    n = ingest_folder(tmp_path, "acme", s3=s3, s3vectors=sv, embed_fn=lambda texts: [[0.0] * 3 for _ in texts])

    assert ("rag-docs", "acme/a.md") in s3.objects and ("rag-docs", "acme/b.txt") in s3.objects
    stored = [v for _, _, batch in sv.calls for v in batch]
    assert n == len(stored) > 2
    assert all(v["metadata"]["tenant"] == "acme" for v in stored)
