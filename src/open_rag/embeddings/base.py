"""Provider-independent embedding interface and errors."""

from collections.abc import Sequence
from typing import Any, Protocol, runtime_checkable

from open_rag.embeddings.models import EmbeddingInput, EmbeddingResult


class EmbeddingProviderError(RuntimeError):
    """Raised when an embedding provider cannot load or use its model."""


@runtime_checkable
class EmbeddingProvider(Protocol):
    """Contract implemented by embedding providers.

    Providers return vectors in the same order as the inputs. Source IDs and metadata
    must be carried into each corresponding result.
    """

    def embed_text(
        self,
        text: str,
        *,
        item_id: str | None = None,
        document_id: str | None = None,
        chunk_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> EmbeddingResult:
        """Embed one text, optionally retaining source identities."""
        ...

    def embed_many(self, items: Sequence[EmbeddingInput]) -> list[EmbeddingResult]:
        """Embed a batch in input order; an empty batch returns an empty list."""
        ...
