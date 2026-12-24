"""Deterministic character-based document chunking."""

from hashlib import sha256

from pydantic import BaseModel, ConfigDict, Field, model_validator

from open_rag.core import Document, DocumentChunk


class ChunkingConfig(BaseModel):
    """Validated character-count chunk size and overlap settings."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    chunk_size: int = Field(default=1000, gt=0, strict=True)
    overlap: int = Field(default=100, ge=0, strict=True)

    @model_validator(mode="after")
    def overlap_must_be_smaller_than_chunk_size(self) -> "ChunkingConfig":
        """Require the stride to move forward for every chunk."""
        if self.overlap >= self.chunk_size:
            raise ValueError("overlap must be smaller than chunk_size")
        return self


class CharacterChunker:
    """Split a document into deterministic, overlapping character windows.

    Chunk sizes and offsets count Python Unicode code points, not model tokens or bytes.
    """

    def __init__(self, config: ChunkingConfig | None = None) -> None:
        self.config = config or ChunkingConfig()

    def chunk(self, document: Document) -> list[DocumentChunk]:
        """Return non-empty chunks that retain their source ID and metadata."""
        if not document.text or not document.text.strip():
            return []

        chunks: list[DocumentChunk] = []
        stride = self.config.chunk_size - self.config.overlap
        start = 0
        while start < len(document.text):
            end = min(start + self.config.chunk_size, len(document.text))
            text = document.text[start:end]
            if text.strip():
                chunk_index = len(chunks)
                chunks.append(
                    DocumentChunk(
                        id=self._chunk_id(document.id, chunk_index, start, end, text),
                        text=text,
                        source_document_id=document.id,
                        chunk_index=chunk_index,
                        start_char=start,
                        end_char=end,
                        metadata=dict(document.metadata),
                    )
                )
            if end == len(document.text):
                break
            start += stride

        return chunks

    @staticmethod
    def _chunk_id(source_document_id: str, index: int, start: int, end: int, text: str) -> str:
        """Hash stable source and position inputs so repeated chunking returns the same IDs."""
        identity = f"{source_document_id}\0{index}\0{start}\0{end}\0{text}".encode()
        return f"chunk_{sha256(identity).hexdigest()}"
