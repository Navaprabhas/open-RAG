"""Tests for the public document data contract."""

import pytest
from pydantic import ValidationError

from open_rag import Document


def test_document_accepts_text_and_metadata() -> None:
    document = Document(
        id="doc-1",
        text="A useful passage.",
        metadata={"source": "guide.md", "page": 4},
    )

    assert document.id == "doc-1"
    assert document.text == "A useful passage."
    assert document.metadata == {"source": "guide.md", "page": 4}


def test_document_defaults_to_independent_empty_metadata() -> None:
    first = Document(id="doc-1", text="First document.")
    second = Document(id="doc-2", text="Second document.")

    first.metadata["source"] = "first.txt"

    assert second.metadata == {}


@pytest.mark.parametrize("value", ["", "   ", "\n\t"])
def test_document_rejects_blank_id(value: str) -> None:
    with pytest.raises(ValidationError, match="must not be blank"):
        Document(id=value, text="Document text.")


def test_document_accepts_empty_text_for_empty_sources() -> None:
    document = Document(id="empty-doc", text="")

    assert document.text == ""


def test_document_rejects_unexpected_fields() -> None:
    with pytest.raises(ValidationError, match="extra_forbidden"):
        Document(id="doc-1", text="Document text.", embedding=[0.1, 0.2])
