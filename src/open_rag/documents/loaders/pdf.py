"""PDF loader backed by the optional PyMuPDF dependency."""

from pathlib import Path

from open_rag.core import Document
from open_rag.documents.errors import (
    DocumentLoadError,
    EncryptedDocumentError,
    UnsupportedDocumentFormatError,
)
from open_rag.documents.loaders.base import build_document, validate_source_path
from open_rag.documents.normalization import TextNormalizer


class PDFLoader:
    """Extract page text from a PDF using PyMuPDF.

    Install the ``pdf`` extra to enable this loader. Password-protected PDFs and image-only
    pages are not handled by this text-extraction loader.
    """

    def __init__(self, normalizer: TextNormalizer | None = None) -> None:
        self._normalizer = normalizer or TextNormalizer()

    def load(self, source: str | Path, *, document_id: str | None = None) -> Document:
        """Extract text from all pages and record page-count metadata."""
        path = validate_source_path(source, format_name="pdf", extensions=frozenset({".pdf"}))
        try:
            import pymupdf
        except ImportError as error:
            raise DocumentLoadError(
                "PDF loading requires the optional dependency; install open-rag[pdf]."
            ) from error

        try:
            with path.open("rb") as source_file:
                header = source_file.read(1024)
        except OSError as error:
            raise DocumentLoadError(f"Could not read PDF file '{path}'.") from error
        if not header:
            raise DocumentLoadError(f"PDF file is empty: {path}")
        if b"%PDF-" not in header:
            raise UnsupportedDocumentFormatError(f"File contents are not a PDF document: {path}")

        try:
            with pymupdf.open(path) as pdf:
                if not pdf.is_pdf:
                    raise UnsupportedDocumentFormatError(
                        f"File contents are not a PDF document: {path}"
                    )
                if pdf.needs_pass:
                    raise EncryptedDocumentError(
                        f"Password-protected PDFs are not supported: {path}"
                    )
                page_count = pdf.page_count
                raw_text = "\n\n".join(page.get_text("text", sort=True) for page in pdf)
        except (
            pymupdf.FileDataError,
            pymupdf.EmptyFileError,
            OSError,
            RuntimeError,
            ValueError,
        ) as error:
            raise DocumentLoadError(f"Could not parse PDF file '{path}'.") from error

        text = self._normalizer.normalize(raw_text)
        return build_document(
            path=path,
            text=text,
            format_name="pdf",
            document_id=document_id,
            additional_metadata={"page_count": page_count},
        )
