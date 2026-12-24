"""Tests for provider-neutral embedding contracts."""

import pytest
from pydantic import ValidationError

from open_rag import Document, DocumentChunk, EmbeddingConfig, EmbeddingInput, EmbeddingResult


@pytest.mark.parametrize(
    "settings",
    [
        {"batch_size": 0},
        {"batch_size": -1},
        {"batch_size": True},
        {"expected_dimensions": 0},
        {"expected_dimensions": -2},
        {"expected_dimensions": 3.5},
    ],
)
def test_embedding_config_rejects_invalid_dimensions_and_batch_size(
    settings: dict[str, object],
) -> None:
    with pytest.raises(ValidationError):
        EmbeddingConfig(**settings)


def test_embedding_config_accepts_provider_neutral_settings() -> None:
    config = EmbeddingConfig(batch_size=8, expected_dimensions=384, normalize_embeddings=False)

    assert config.batch_size == 8
    assert config.expected_dimensions == 384
    assert config.normalize_embeddings is False


@pytest.mark.parametrize("text", ["", "   ", "\n\t"])
def test_embedding_input_rejects_empty_or_whitespace_text(text: str) -> None:
    with pytest.raises(ValidationError, match="text must not be blank"):
        EmbeddingInput(text=text)


def test_input_from_document_preserves_document_id_and_metadata() -> None:
    document = Document(id="doc-42", text="Some document text", metadata={"source": "a.txt"})

    item = EmbeddingInput.from_document(document)

    assert item.id == "doc-42"
    assert item.document_id == "doc-42"
    assert item.chunk_id is None
    assert item.metadata == {"source": "a.txt"}


def test_input_from_chunk_preserves_chunk_and_document_ids() -> None:
    chunk = DocumentChunk(
        id="chunk-42",
        text="A piece of text",
        source_document_id="doc-42",
        chunk_index=0,
        start_char=0,
        end_char=15,
        metadata={"source": "a.txt"},
    )

    item = EmbeddingInput.from_chunk(chunk)

    assert item.id == "chunk-42"
    assert item.document_id == "doc-42"
    assert item.chunk_id == "chunk-42"
    assert item.metadata == {"source": "a.txt"}


@pytest.mark.parametrize("vector", [[], [float("nan")], [float("inf")], [-float("inf")]])
def test_embedding_result_rejects_empty_or_non_finite_vectors(vector: list[float]) -> None:
    with pytest.raises(ValidationError):
        EmbeddingResult(id="item-1", vector=vector)


def test_embedding_result_exposes_dimension_count() -> None:
    result = EmbeddingResult(id="item-1", vector=[0.1, 0.2, 0.3])

    assert result.dimensions == 3
