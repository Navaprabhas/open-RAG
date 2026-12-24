"""Unit tests for Sentence Transformers using injected fake models only."""

import sys
from types import SimpleNamespace
from typing import Any

import pytest
from pydantic import ValidationError

from open_rag import (
    Document,
    DocumentChunk,
    EmbeddingInput,
    EmbeddingProvider,
    EmbeddingProviderError,
    SentenceTransformersConfig,
    SentenceTransformersProvider,
)


class FakeModel:
    """Small model double that records calls and returns configured vectors."""

    def __init__(self, result: Any = None, error: Exception | None = None) -> None:
        self.result = result
        self.error = error
        self.calls: list[tuple[list[str], dict[str, Any]]] = []

    def encode(self, sentences: list[str], **kwargs: Any) -> Any:
        self.calls.append((sentences, kwargs))
        if self.error is not None:
            raise self.error
        if callable(self.result):
            return self.result(sentences)
        if self.result is not None:
            return self.result
        return [[float(len(text)), float(index)] for index, text in enumerate(sentences)]


def make_provider(
    model: FakeModel,
    *,
    batch_size: int = 4,
    expected_dimensions: int | None = 2,
) -> SentenceTransformersProvider:
    config = SentenceTransformersConfig(
        model_name="local/test-model",
        batch_size=batch_size,
        expected_dimensions=expected_dimensions,
    )
    return SentenceTransformersProvider(config, model=model)


def test_sentence_transformer_config_requires_model_and_rejects_invalid_values() -> None:
    with pytest.raises(ValidationError):
        SentenceTransformersConfig()
    with pytest.raises(ValidationError):
        SentenceTransformersConfig(model_name="  ")
    with pytest.raises(ValidationError):
        SentenceTransformersConfig(model_name="model", device=" ")


def test_single_text_embedding_returns_typed_vector_and_keeps_ids() -> None:
    model = FakeModel(result=[[0.25, 0.75]])
    provider = make_provider(model)

    result = provider.embed_text(
        "A passage",
        item_id="chunk-1",
        document_id="doc-1",
        chunk_id="chunk-1",
        metadata={"source": "guide.md"},
    )

    assert result.id == "chunk-1"
    assert result.document_id == "doc-1"
    assert result.chunk_id == "chunk-1"
    assert result.vector == [0.25, 0.75]
    assert result.dimensions == 2
    assert result.metadata == {"source": "guide.md"}
    assert model.calls[0][0] == ["A passage"]
    assert model.calls[0][1] == {
        "batch_size": 4,
        "normalize_embeddings": True,
        "convert_to_numpy": True,
        "show_progress_bar": False,
    }


def test_batch_embedding_preserves_order_and_document_chunk_references() -> None:
    model = FakeModel(result=[[0.1, 0.2], [0.3, 0.4]])
    provider = make_provider(model, batch_size=16)
    document = Document(id="doc-1", text="first text", metadata={"source": "manual.md"})
    chunk = DocumentChunk(
        id="chunk-1",
        text="second text",
        source_document_id="doc-2",
        chunk_index=0,
        start_char=0,
        end_char=11,
        metadata={"page": 2},
    )

    results = provider.embed_many(
        [EmbeddingInput.from_document(document), EmbeddingInput.from_chunk(chunk)]
    )

    assert [result.id for result in results] == ["doc-1", "chunk-1"]
    assert [result.document_id for result in results] == ["doc-1", "doc-2"]
    assert [result.chunk_id for result in results] == [None, "chunk-1"]
    assert [result.metadata for result in results] == [{"source": "manual.md"}, {"page": 2}]
    assert model.calls[0][0] == ["first text", "second text"]
    assert model.calls[0][1]["batch_size"] == 16


def test_empty_batch_returns_empty_without_calling_provider() -> None:
    model = FakeModel()
    provider = make_provider(model)

    assert provider.embed_many([]) == []
    assert model.calls == []


def test_single_text_rejects_blank_input_before_provider_call() -> None:
    model = FakeModel()
    provider = make_provider(model)

    with pytest.raises(ValidationError, match="text must not be blank"):
        provider.embed_text(" \n ")
    assert model.calls == []


@pytest.mark.parametrize(
    "output, message",
    [
        ([[0.1, 0.2]], "1 vectors for 2 input texts"),
        ([[0.1, 0.2], [0.3]], "inconsistent dimensions"),
        ([[0.1, float("nan")], [0.3, 0.4]], "non-finite"),
        ([[0.1, float("inf")], [0.3, 0.4]], "non-finite"),
        ([[0.1, 0.2], ["0.1", "0.2"]], "non-numeric"),
    ],
)
def test_batch_embedding_rejects_malformed_provider_vectors(output: Any, message: str) -> None:
    provider = make_provider(FakeModel(result=output), expected_dimensions=None)
    items = [EmbeddingInput(text="first"), EmbeddingInput(text="second")]

    with pytest.raises(EmbeddingProviderError, match=message):
        provider.embed_many(items)


def test_expected_dimension_is_enforced() -> None:
    provider = make_provider(FakeModel(result=[[0.1, 0.2, 0.3]]), expected_dimensions=2)

    with pytest.raises(EmbeddingProviderError, match="expected 2"):
        provider.embed_text("text")


def test_inferred_dimension_must_remain_stable_between_batches() -> None:
    model = FakeModel(result=[[0.1, 0.2]])
    provider = make_provider(model, expected_dimensions=None)
    provider.embed_text("first")
    model.result = [[0.1, 0.2, 0.3]]

    with pytest.raises(EmbeddingProviderError, match="already returned 2"):
        provider.embed_text("second")


def test_model_errors_are_wrapped_in_provider_error() -> None:
    provider = make_provider(FakeModel(error=OSError("device failure")))

    with pytest.raises(EmbeddingProviderError, match="failed to encode text") as error:
        provider.embed_text("text")

    assert isinstance(error.value.__cause__, OSError)


def test_provider_implements_protocol() -> None:
    assert isinstance(make_provider(FakeModel()), EmbeddingProvider)


def test_provider_lazily_loads_selected_model_with_local_options(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, dict[str, Any]]] = []
    model = FakeModel()

    def fake_constructor(model_name: str, **kwargs: Any) -> FakeModel:
        calls.append((model_name, kwargs))
        return model

    monkeypatch.setitem(
        sys.modules,
        "sentence_transformers",
        SimpleNamespace(SentenceTransformer=fake_constructor),
    )
    config = SentenceTransformersConfig(
        model_name="local/encoder",
        device="cpu",
        local_files_only=True,
    )

    provider = SentenceTransformersProvider(config)

    assert provider._model is model
    assert calls == [
        (
            "local/encoder",
            {"local_files_only": True, "device": "cpu"},
        )
    ]


def test_model_loading_errors_are_wrapped_in_provider_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken_constructor(model_name: str, **kwargs: Any) -> FakeModel:
        raise OSError(f"could not load {model_name} on {kwargs['device']}")

    monkeypatch.setitem(
        sys.modules,
        "sentence_transformers",
        SimpleNamespace(SentenceTransformer=broken_constructor),
    )

    with pytest.raises(EmbeddingProviderError, match="Could not load") as error:
        SentenceTransformersProvider(
            SentenceTransformersConfig(model_name="local/broken", device="cpu")
        )

    assert isinstance(error.value.__cause__, OSError)


def test_sentence_transformer_config_requires_boolean_local_files_only() -> None:
    with pytest.raises(ValidationError):
        SentenceTransformersConfig(model_name="local/model", local_files_only="true")
