"""Validated data models shared by RAG components."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Document(BaseModel):
    """Text and metadata identified by a caller-provided ID.

    This model is a data contract for future ingestion and retrieval components. It does not
    perform file loading, chunking, embedding, indexing, or retrieval.
    """

    model_config = ConfigDict(extra="forbid")

    id: str = Field(description="Stable identifier assigned by the caller.")
    text: str = Field(
        description="The document's text content; empty text is valid for empty source files."
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Optional caller-defined metadata associated with the document.",
    )

    @field_validator("id")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        """Reject values containing only whitespace while preserving meaningful source text."""
        if not value.strip():
            raise ValueError("must not be blank")
        return value


class DocumentChunk(BaseModel):
    """A text slice that points back to the source document and character range."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(description="Deterministic identifier for this chunk.")
    text: str = Field(min_length=1, description="Non-empty text for this chunk.")
    source_document_id: str = Field(description="ID of the document this chunk came from.")
    chunk_index: int = Field(ge=0, description="Zero-based position in the source document.")
    start_char: int = Field(ge=0, description="Inclusive source text character offset.")
    end_char: int = Field(ge=1, description="Exclusive source text character offset.")
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("id", "source_document_id")
    @classmethod
    def reject_blank_identifiers(cls, value: str) -> str:
        """Keep IDs useful for stable references."""
        if not value.strip():
            raise ValueError("must not be blank")
        return value

    @model_validator(mode="after")
    def validate_source_span(self) -> "DocumentChunk":
        """Require the source span to describe exactly the stored text."""
        if self.end_char <= self.start_char:
            raise ValueError("end_char must be greater than start_char")
        if self.end_char - self.start_char != len(self.text):
            raise ValueError("source span length must match chunk text length")
        return self
