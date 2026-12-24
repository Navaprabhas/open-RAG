"""Optional local embedding provider powered by Sentence Transformers."""

from collections.abc import Sequence
from math import isfinite
from numbers import Real
from threading import Lock
from typing import Any, Protocol

from pydantic import Field, field_validator

from open_rag.embeddings.base import EmbeddingProviderError
from open_rag.embeddings.models import EmbeddingConfig, EmbeddingInput, EmbeddingResult


class SentenceTransformersConfig(EmbeddingConfig):
    """Sentence Transformers model and local execution settings.

    ``model_name`` may be a local model directory or a model repository identifier.
    Set ``local_files_only`` to prevent the library from downloading missing files.
    """

    model_name: str = Field(min_length=1)
    device: str | None = None
    local_files_only: bool = Field(default=False, strict=True)

    @field_validator("model_name")
    @classmethod
    def reject_blank_model_name(cls, value: str) -> str:
        """Require an explicit model reference."""
        if not value.strip():
            raise ValueError("model_name must not be blank")
        return value

    @field_validator("device")
    @classmethod
    def reject_blank_device(cls, value: str | None) -> str | None:
        """Allow an omitted device while rejecting unusable whitespace values."""
        if value is not None and not value.strip():
            raise ValueError("device must not be blank")
        return value


class SentenceTransformerModel(Protocol):
    """Small structural model contract, also convenient for tests and injection."""

    def encode(
        self,
        sentences: list[str],
        *,
        batch_size: int,
        normalize_embeddings: bool,
        convert_to_numpy: bool,
        show_progress_bar: bool,
    ) -> Any:
        """Encode sentences and return one dense vector per sentence."""
        ...


class SentenceTransformersProvider:
    """Encode text locally through an injected or lazily loaded model.

    The Sentence Transformers package is imported only when ``model`` is omitted,
    keeping this provider optional for users of the core protocols and fake models.
    """

    def __init__(
        self,
        config: SentenceTransformersConfig,
        *,
        model: SentenceTransformerModel | None = None,
    ) -> None:
        self.config = config
        self._dimensions = config.expected_dimensions
        self._dimension_lock = Lock()

        if model is not None:
            self._model = model
            return

        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise EmbeddingProviderError(
                "Sentence Transformers is not installed. Install open-rag[embeddings]."
            ) from exc

        model_options: dict[str, Any] = {"local_files_only": config.local_files_only}
        if config.device is not None:
            model_options["device"] = config.device

        try:
            self._model = SentenceTransformer(config.model_name, **model_options)
        except Exception as exc:
            raise EmbeddingProviderError(
                f"Could not load Sentence Transformers model {config.model_name!r}."
            ) from exc

    def embed_text(
        self,
        text: str,
        *,
        item_id: str | None = None,
        document_id: str | None = None,
        chunk_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> EmbeddingResult:
        """Embed one text and retain any supplied source identifiers."""
        item = EmbeddingInput(
            text=text,
            id=item_id,
            document_id=document_id,
            chunk_id=chunk_id,
            metadata=metadata or {},
        )
        return self.embed_many([item])[0]

    def embed_many(self, items: Sequence[EmbeddingInput]) -> list[EmbeddingResult]:
        """Embed a batch, checking count, finiteness, and consistent dimensions."""
        if not items:
            return []
        if any(not isinstance(item, EmbeddingInput) for item in items):
            raise TypeError("items must contain only EmbeddingInput instances")

        try:
            encoded = self._model.encode(
                [item.text for item in items],
                batch_size=self.config.batch_size,
                normalize_embeddings=self.config.normalize_embeddings,
                convert_to_numpy=True,
                show_progress_bar=False,
            )
        except Exception as exc:
            raise EmbeddingProviderError("Sentence Transformers failed to encode text.") from exc

        vectors = self._coerce_vectors(encoded, len(items))
        dimension = len(vectors[0])
        if any(len(vector) != dimension for vector in vectors):
            raise EmbeddingProviderError("Provider returned vectors with inconsistent dimensions.")
        if (
            self.config.expected_dimensions is not None
            and dimension != self.config.expected_dimensions
        ):
            raise EmbeddingProviderError(
                f"Provider returned {dimension} dimensions; expected "
                f"{self.config.expected_dimensions}."
            )

        with self._dimension_lock:
            if self._dimensions is None:
                self._dimensions = dimension
            elif dimension != self._dimensions:
                raise EmbeddingProviderError(
                    f"Provider returned {dimension} dimensions; this provider already "
                    f"returned {self._dimensions}."
                )

        return [
            EmbeddingResult(
                id=item.id,
                vector=vector,
                document_id=item.document_id,
                chunk_id=item.chunk_id,
                metadata=dict(item.metadata),
            )
            for item, vector in zip(items, vectors, strict=True)
        ]

    @staticmethod
    def _coerce_vectors(encoded: Any, expected_count: int) -> list[list[float]]:
        """Convert array-like model output and reject malformed vectors."""
        if hasattr(encoded, "tolist"):
            encoded = encoded.tolist()
        if isinstance(encoded, (str, bytes)) or not isinstance(encoded, Sequence):
            raise EmbeddingProviderError("Provider returned a non-sequence embedding result.")

        rows = list(encoded)
        if (
            expected_count == 1
            and rows
            and all(not isinstance(value, (Sequence, str, bytes)) for value in rows)
        ):
            rows = [rows]
        if len(rows) != expected_count:
            raise EmbeddingProviderError(
                f"Provider returned {len(rows)} vectors for {expected_count} input texts."
            )

        vectors: list[list[float]] = []
        for row in rows:
            if hasattr(row, "tolist"):
                row = row.tolist()
            if isinstance(row, (str, bytes)) or not isinstance(row, Sequence) or not row:
                raise EmbeddingProviderError("Provider returned an empty or malformed vector.")

            vector: list[float] = []
            for value in row:
                if isinstance(value, (str, bytes, bool)) or not isinstance(value, Real):
                    raise EmbeddingProviderError("Provider returned a non-numeric vector value.")
                component = float(value)
                if not isfinite(component):
                    raise EmbeddingProviderError("Provider returned a non-finite vector value.")
                vector.append(component)
            vectors.append(vector)
        return vectors
