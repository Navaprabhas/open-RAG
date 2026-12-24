"""Tests for deterministic character chunking and source references."""

import pytest
from pydantic import ValidationError

from open_rag import CharacterChunker, ChunkingConfig, Document


def test_chunker_splits_at_configured_boundaries_with_overlap() -> None:
    document = Document(id="doc-1", text="abcdefghij")
    chunker = CharacterChunker(ChunkingConfig(chunk_size=4, overlap=2))

    chunks = chunker.chunk(document)

    assert [chunk.text for chunk in chunks] == ["abcd", "cdef", "efgh", "ghij"]
    assert [(chunk.start_char, chunk.end_char) for chunk in chunks] == [
        (0, 4),
        (2, 6),
        (4, 8),
        (6, 10),
    ]


def test_chunker_returns_one_short_chunk_when_text_is_smaller_than_size() -> None:
    chunks = CharacterChunker(ChunkingConfig(chunk_size=20, overlap=3)).chunk(
        Document(id="doc-1", text="short text")
    )

    assert len(chunks) == 1
    assert chunks[0].text == "short text"
    assert chunks[0].start_char == 0
    assert chunks[0].end_char == len("short text")


def test_chunker_preserves_source_id_and_metadata() -> None:
    document = Document(
        id="source-42",
        text="abcdefgh",
        metadata={"source": "notes.md", "section": "intro"},
    )

    chunks = CharacterChunker(ChunkingConfig(chunk_size=4, overlap=1)).chunk(document)

    assert [chunk.source_document_id for chunk in chunks] == ["source-42"] * 3
    assert [chunk.chunk_index for chunk in chunks] == [0, 1, 2]
    assert all(chunk.metadata == document.metadata for chunk in chunks)
    assert all(chunk.metadata is not document.metadata for chunk in chunks)


def test_chunk_ids_are_deterministic_and_include_source_identity() -> None:
    chunker = CharacterChunker(ChunkingConfig(chunk_size=4, overlap=1))
    document = Document(id="source-42", text="abcdefgh")

    first = chunker.chunk(document)
    repeated = chunker.chunk(document)
    other_source = chunker.chunk(Document(id="another-source", text=document.text))

    assert [chunk.id for chunk in first] == [chunk.id for chunk in repeated]
    assert first[0].id != other_source[0].id


@pytest.mark.parametrize("text", ["", "   ", "\n\t"])
def test_chunker_returns_no_empty_chunks(text: str) -> None:
    chunks = CharacterChunker().chunk(Document(id="empty-source", text=text))

    assert chunks == []


@pytest.mark.parametrize(
    "settings",
    [
        {"chunk_size": 0, "overlap": 0},
        {"chunk_size": -1, "overlap": 0},
        {"chunk_size": 5, "overlap": -1},
        {"chunk_size": 5, "overlap": 5},
        {"chunk_size": 5, "overlap": 6},
    ],
)
def test_chunking_config_rejects_invalid_values(settings: dict[str, int]) -> None:
    with pytest.raises(ValidationError):
        ChunkingConfig(**settings)


def test_chunking_config_rejects_boolean_sizes() -> None:
    with pytest.raises(ValidationError):
        ChunkingConfig(chunk_size=True, overlap=0)
