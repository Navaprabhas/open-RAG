"""Validated, provider-neutral embedding data models."""

from math import isfinite
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from open_rag.core import Document, DocumentChunk


class EmbeddingConfig(BaseModel):
    """Settings shared by local and remote embedding providers."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    batch_size: int = Field(default=32, gt=0, strict=True)
    expected_dimensions: int | None = Field(default=None, gt=0, strict=True)
    normalize_embeddings: bool = Field(default=True, strict=True)


class EmbeddingInput(BaseModel):
    """Text to embed, with optional source identities to carry through the result."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str
    id: str | None = Field(default=None, description="ID of the item being embedded.")
    document_id: str | None = Field(
        default=None,
        description="ID of the source document, when the input belongs to one.",
    )
    chunk_id: str | None = Field(
        default=None,
        description="ID of the source chunk, when the input is a chunk.",
    )
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        """Avoid spending provider work on text with no content."""
        if not value.strip():
            raise ValueError("text must not be blank")
        return value

    @field_validator("id", "document_id", "chunk_id")
    @classmethod
    def reject_blank_ids(cls, value: str | None) -> str | None:
        """Keep optional identifiers useful for joining results back to their source."""
        if value is not None and not value.strip():
            raise ValueError("IDs must not be blank")
        return value

    @classmethod
    def from_document(cls, document: Document) -> "EmbeddingInput":
        """Build an input that retains a document's ID and metadata."""
        return cls(
            text=document.text,
            id=document.id,
            document_id=document.id,
            metadata=dict(document.metadata),
        )

    @classmethod
    def from_chunk(cls, chunk: DocumentChunk) -> "EmbeddingInput":
        """Build an input that retains both the chunk and its source document IDs."""
        return cls(
            text=chunk.text,
            id=chunk.id,
            document_id=chunk.source_document_id,
            chunk_id=chunk.id,
            metadata=dict(chunk.metadata),
        )


class EmbeddingResult(BaseModel):
    """A dense vector with the identity and metadata of its source text."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str | None = Field(default=None, description="ID of the item that was embedded.")
    vector: list[float] = Field(min_length=1)
    document_id: str | None = None
    chunk_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("id", "document_id", "chunk_id")
    @classmethod
    def reject_blank_ids(cls, value: str | None) -> str | None:
        """Keep optional identifiers useful for joining results back to their source."""
        if value is not None and not value.strip():
            raise ValueError("IDs must not be blank")
        return value

    @field_validator("vector")
    @classmethod
    def require_finite_vector(cls, value: list[float]) -> list[float]:
        """Reject NaN and infinity so downstream storage gets valid numeric values."""
        if any(not isfinite(component) for component in value):
            raise ValueError("vector values must be finite")
        return value

    @property
    def dimensions(self) -> int:
        """Number of values in this embedding vector."""
        return len(self.vector)
