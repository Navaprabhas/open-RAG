"""Text normalization kept independent from file loading and chunking."""

import unicodedata


class TextNormalizer:
    """Normalize Unicode, line endings, null bytes, and outer whitespace.

    The normalizer deliberately preserves inner spaces and blank lines so that Markdown,
    code blocks, and paragraph boundaries remain useful to downstream applications.
    """

    def normalize(self, text: str) -> str:
        """Return normalized text without changing meaningful internal spacing."""
        normalized = unicodedata.normalize("NFC", text)
        normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
        normalized = normalized.replace("\x00", "")
        return normalized.strip()
