"""UTF-8 loaders for plain text and Markdown files."""

from pathlib import Path
from typing import ClassVar

from open_rag.core import Document
from open_rag.documents.errors import DocumentLoadError
from open_rag.documents.loaders.base import build_document, validate_source_path
from open_rag.documents.normalization import TextNormalizer


class _Utf8TextLoader:
    """Shared strict UTF-8 file reading for text-based document formats."""

    format_name: ClassVar[str]
    extensions: ClassVar[frozenset[str]]

    def __init__(self, normalizer: TextNormalizer | None = None) -> None:
        self._normalizer = normalizer or TextNormalizer()

    def load(self, source: str | Path, *, document_id: str | None = None) -> Document:
        """Read and normalize a UTF-8 document, preserving an empty source as empty text."""
        path = validate_source_path(
            source,
            format_name=self.format_name,
            extensions=self.extensions,
        )
        try:
            raw_text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise DocumentLoadError(f"Could not read {self.format_name} file '{path}'.") from error

        text = self._normalizer.normalize(raw_text)
        return build_document(
            path=path,
            text=text,
            format_name=self.format_name,
            document_id=document_id,
        )


class TxtLoader(_Utf8TextLoader):
    """Load plain-text files encoded as UTF-8."""

    format_name = "txt"
    extensions = frozenset({".txt"})


class MarkdownLoader(_Utf8TextLoader):
    """Load Markdown files encoded as UTF-8."""

    format_name = "markdown"
    extensions = frozenset({".md", ".markdown"})
