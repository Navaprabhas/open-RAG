"""Tests for the text, Markdown, and PDF loaders."""

import pytest

from open_rag import (
    DocumentLoader,
    DocumentLoadError,
    EncryptedDocumentError,
    MarkdownLoader,
    PDFLoader,
    TxtLoader,
    UnsupportedDocumentFormatError,
)

pymupdf = pytest.importorskip("pymupdf")


def test_txt_loader_normalizes_text_and_records_source(tmp_path) -> None:
    path = tmp_path / "guide.txt"
    path.write_bytes(b"  First line.\r\nSecond line.  ")
    loader = TxtLoader()

    document = loader.load(path)

    assert isinstance(loader, DocumentLoader)
    assert document.text == "First line.\nSecond line."
    assert document.metadata == {"source": path.as_posix(), "format": "txt"}
    assert loader.load(path).id == document.id


def test_txt_loader_preserves_empty_files_as_empty_documents(tmp_path) -> None:
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")

    document = TxtLoader().load(path)

    assert document.text == ""
    assert document.metadata["format"] == "txt"


def test_txt_loader_rejects_invalid_utf8(tmp_path) -> None:
    path = tmp_path / "broken.txt"
    path.write_bytes(b"\xff\xfe")

    with pytest.raises(DocumentLoadError, match="Could not read txt file"):
        TxtLoader().load(path)


def test_text_loader_rejects_an_unexpected_extension(tmp_path) -> None:
    path = tmp_path / "guide.bin"
    path.write_text("text", encoding="utf-8")

    with pytest.raises(UnsupportedDocumentFormatError, match=r"expected extension \.txt"):
        TxtLoader().load(path)


def test_text_loader_reports_missing_files(tmp_path) -> None:
    with pytest.raises(DocumentLoadError, match="does not exist"):
        TxtLoader().load(tmp_path / "missing.txt")


def test_markdown_loader_supports_markdown_suffixes_and_preserves_markup(tmp_path) -> None:
    path = tmp_path / "guide.MARKDOWN"
    path.write_text("# Guide\n\n- first\n- second", encoding="utf-8")

    document = MarkdownLoader().load(path, document_id="handbook")

    assert document.id == "handbook"
    assert document.text == "# Guide\n\n- first\n- second"
    assert document.metadata["format"] == "markdown"
    assert document.metadata["source"] == path.as_posix()


def test_pdf_loader_extracts_text_and_page_count(tmp_path) -> None:
    path = tmp_path / "guide.pdf"
    pdf = pymupdf.open()
    pdf.new_page().insert_text((72, 72), "First page text")
    pdf.new_page().insert_text((72, 72), "Second page text")
    pdf.save(path)
    pdf.close()

    document = PDFLoader().load(path)

    assert "First page text" in document.text
    assert "Second page text" in document.text
    assert document.metadata["page_count"] == 2
    assert document.metadata["format"] == "pdf"
    assert document.metadata["source"] == path.as_posix()


def test_pdf_loader_preserves_empty_text_from_image_only_pages(tmp_path) -> None:
    path = tmp_path / "image-only.pdf"
    pdf = pymupdf.open()
    pdf.new_page()
    pdf.save(path)
    pdf.close()

    document = PDFLoader().load(path)

    assert document.text == ""
    assert document.metadata["page_count"] == 1


def test_pdf_loader_reports_malformed_pdf(tmp_path) -> None:
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"%PDF-1.7\nnot a valid PDF structure")

    with pytest.raises(DocumentLoadError, match="Could not parse PDF file"):
        PDFLoader().load(path)


def test_pdf_loader_reports_empty_pdf(tmp_path) -> None:
    path = tmp_path / "empty.pdf"
    path.write_bytes(b"")

    with pytest.raises(DocumentLoadError, match="PDF file is empty"):
        PDFLoader().load(path)


def test_pdf_loader_rejects_non_pdf_contents(tmp_path) -> None:
    path = tmp_path / "text.pdf"
    path.write_text("plain text", encoding="utf-8")

    with pytest.raises(UnsupportedDocumentFormatError, match="contents are not a PDF"):
        PDFLoader().load(path)


def test_pdf_loader_rejects_password_protected_pdf(tmp_path) -> None:
    path = tmp_path / "protected.pdf"
    pdf = pymupdf.open()
    pdf.new_page().insert_text((72, 72), "Protected page")
    pdf.save(path, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="secret")
    pdf.close()

    with pytest.raises(EncryptedDocumentError, match="Password-protected PDFs"):
        PDFLoader().load(path)
