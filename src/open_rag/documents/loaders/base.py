"""Shared loader contracts and source-document construction helpers."""

from collections.abc import Mapping
from hashlib import sha256
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from open_rag.core import Document
from open_rag.documents.errors import DocumentLoadError, UnsupportedDocumentFormatError


@runtime_checkable
class DocumentLoader(Protocol):
    """Common interface implemented by built-in and application-defined loaders."""

    def load(self, source: str | Path, *, document_id: str | None = None) -> Document:
        """Load one source file as a document."""


def validate_source_path(
    source: str | Path,
    *,
    format_name: str,
    extensions: frozenset[str],
) -> Path:
    """Validate a local source path and its expected file extension."""
    path = Path(source)
    if not path.exists():
        raise DocumentLoadError(f"Source file does not exist: {path}")
    if not path.is_file():
        raise DocumentLoadError(f"Source path is not a file: {path}")
    if path.suffix.lower() not in extensions:
        expected = ", ".join(sorted(extensions))
        raise UnsupportedDocumentFormatError(
            f"{format_name} loader expected extension {expected}; received '{path.suffix}'."
        )
    return path


def build_document(
    *,
    path: Path,
    text: str,
    format_name: str,
    document_id: str | None,
    additional_metadata: Mapping[str, Any] | None = None,
) -> Document:
    """Build a source document with a stable default ID and source metadata."""
    source_reference = path.as_posix()
    if document_id is None:
        identity = f"{format_name}\0{source_reference}\0{text}".encode()
        resolved_id = f"{format_name}_{sha256(identity).hexdigest()}"
    else:
        resolved_id = document_id

    metadata: dict[str, Any] = {"source": source_reference, "format": format_name}
    if additional_metadata is not None:
        metadata.update(additional_metadata)

    return Document(id=resolved_id, text=text, metadata=metadata)
