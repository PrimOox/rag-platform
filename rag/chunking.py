"""Step 7 — chunking: split documents into pieces small enough to be about one idea.

Why: an embedding is ONE vector for the whole text. Step 5 showed that a long text
becomes an "average" of its ideas and loses to a short, vague one. So before
embedding, every document is cut into chunks of ~800 characters. Neighbouring
chunks share ~100 characters (the overlap), so a sentence cut at the border still
appears whole in one of them.

Run the tests with `make test`. They describe exactly what "done" means.
"""
from dataclasses import dataclass
from pathlib import Path

SUPPORTED = {".md", ".txt"}


@dataclass
class Chunk:
    source: str      # file name the chunk came from, e.g. "trino-security.md"
    chunk_id: str    # unique id, e.g. "trino-security.md#3"
    text: str


def load_documents(folder: str | Path) -> list[tuple[str, str]]:
    """Read every .md/.txt file in a folder. Returns [(file name, text), ...], sorted by name."""
    folder = Path(folder)
    return [
        (p.name, p.read_text(encoding="utf-8"))
        for p in sorted(folder.iterdir())
        if p.is_file() and p.suffix.lower() in SUPPORTED
    ]


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Split text into chunks of at most `size` characters that never cut a word in half,
    where each chunk starts about `overlap` characters before the previous one ended.

    Edge cases the tests check: empty text -> [], short text -> one chunk.
    """
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    start = 0
    chunks = []
    while start < len(text):
        end = start + size
        if end >= len(text):  # last piece
            chunks.append(text[start:].strip())
            if not chunks[-1]:  # remove empty chunk if text ends with whitespace
                chunks.pop()
            break
        else:
            # move `end` back to the last space or newline inside text[start:end]
            end = max(text.rfind(" ", start, end), text.rfind("\n", start, end))
            if end == -1:  # no space found, take the whole chunk
                end = start + size
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            # next start = end - overlap, then move it FORWARD to the next space
            next_start = end - overlap
            next_start = max(next_start, text.find(" ", next_start, len(text)))
            if next_start == -1:  # no space found, move to the end of the text
                next_start = len(text)
            start = max(start + 1, next_start)  # ensure start always grows
    
    return chunks


def chunk_documents(docs: list[tuple[str, str]], size: int = 800, overlap: int = 100) -> list[Chunk]:
    """Turn [(source, text)] into Chunk objects with ids "source#0", "source#1", ..."""
    return [
        Chunk(source=source, chunk_id=f"{source}#{i}", text=piece)
        for source, text in docs
        for i, piece in enumerate(chunk_text(text, size, overlap))
    ]
