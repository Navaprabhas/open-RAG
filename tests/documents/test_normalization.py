"""Tests for the standalone text normalizer."""

from open_rag import TextNormalizer


def test_normalizer_canonicalizes_unicode_and_line_endings() -> None:
    normalized = TextNormalizer().normalize("  Cafe\u0301\r\nsecond line\rthird\x00  ")

    assert normalized == "Café\nsecond line\nthird"


def test_normalizer_preserves_inner_spacing_and_blank_lines() -> None:
    normalized = TextNormalizer().normalize("  # Heading  \n\ncode  block  \n  ")

    assert normalized == "# Heading  \n\ncode  block"


def test_normalizer_keeps_empty_input_empty() -> None:
    assert TextNormalizer().normalize("  \r\n\x00  ") == ""
