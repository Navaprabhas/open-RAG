"""Optional embedding provider implementations."""

from open_rag.embeddings.providers.sentence_transformers import (
    SentenceTransformerModel,
    SentenceTransformersConfig,
    SentenceTransformersProvider,
)

__all__ = [
    "SentenceTransformerModel",
    "SentenceTransformersConfig",
    "SentenceTransformersProvider",
]
