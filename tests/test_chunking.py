import pytest

from rag.chunking import chunk_documents, chunk_text, load_documents

WORDS = [f"word{i}" for i in range(600)]
LONG = " ".join(WORDS)            # ~4.8k characters, all words different


def test_empty_text_gives_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   \n  ") == []


def test_short_text_is_one_chunk():
    assert chunk_text("Trino runs with no security by default.") == [
        "Trino runs with no security by default."
    ]


def test_no_chunk_is_bigger_than_size():
    chunks = chunk_text(LONG, size=200, overlap=40)
    assert len(chunks) > 1
    assert all(len(c) <= 200 for c in chunks)


def test_words_are_never_cut():
    for chunk in chunk_text(LONG, size=200, overlap=40):
        for w in chunk.split():
            assert w in WORDS, f"'{w}' is a piece of a word"


def test_every_word_ends_up_in_some_chunk():
    chunks = chunk_text(LONG, size=200, overlap=40)
    covered = {w for c in chunks for w in c.split()}
    assert covered == set(WORDS)


def test_neighbouring_chunks_overlap():
    chunks = chunk_text(LONG, size=200, overlap=40)
    for prev, nxt in zip(chunks, chunks[1:]):
        first_word_of_next = nxt.split()[0]
        assert first_word_of_next in prev.split(), "the next chunk should start inside the previous one"


def test_overlap_must_be_smaller_than_size():
    with pytest.raises(ValueError):
        chunk_text(LONG, size=100, overlap=100)


def test_load_documents_reads_md_and_txt_only(tmp_path):
    (tmp_path / "b.md").write_text("markdown")
    (tmp_path / "a.txt").write_text("text")
    (tmp_path / "c.pdf").write_text("ignored")
    assert load_documents(tmp_path) == [("a.txt", "text"), ("b.md", "markdown")]


def test_chunk_ids_are_unique_and_point_to_the_source():
    chunks = chunk_documents([("doc.md", LONG)], size=200, overlap=40)
    ids = [c.chunk_id for c in chunks]
    assert len(ids) == len(set(ids))
    assert ids[0] == "doc.md#0" and all(c.source == "doc.md" for c in chunks)
