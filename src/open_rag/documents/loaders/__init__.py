"""Built-in loaders and the common loader interface."""

from open_rag.documents.loaders.base import DocumentLoader
from open_rag.documents.loaders.pdf import PDFLoader
from open_rag.documents.loaders.text import MarkdownLoader, TxtLoader

__all__ = ["DocumentLoader", "MarkdownLoader", "PDFLoader", "TxtLoader"]
