"""Provider-neutral embeddings and optional provider implementations."""

from open_rag.embeddings.base import EmbeddingProvider, EmbeddingProviderError
from open_rag.embeddings.models import EmbeddingConfig, EmbeddingInput, EmbeddingResult
from open_rag.embeddings.providers import (
    SentenceTransformerModel,
    SentenceTransformersConfig,
    SentenceTransformersProvider,
)

__all__ = [
    "EmbeddingConfig",
    "EmbeddingInput",
    "EmbeddingProvider",
    "EmbeddingProviderError",
    "EmbeddingResult",
    "SentenceTransformerModel",
    "SentenceTransformersConfig",
    "SentenceTransformersProvider",
]
