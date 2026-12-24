"""Validated data models shared by RAG components."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Document(BaseModel):
    """Text and metadata identified by a caller-provided ID.

    This model is a data contract for future ingestion and retrieval components. It does not
    perform file loading, chunking, embedding, indexing, or retrieval.
    """

    model_config = ConfigDict(extra="forbid")

    id: str = Field(description="Stable identifier assigned by the caller.")
    text: str = Field(description="The document's text content.")
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Optional caller-defined metadata associated with the document.",
    )

    @field_validator("id", "text")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        """Reject values containing only whitespace while preserving meaningful source text."""
        if not value.strip():
            raise ValueError("must not be blank")
        return value
