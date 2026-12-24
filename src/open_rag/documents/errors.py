"""Errors raised while loading source documents."""


class DocumentLoadError(Exception):
    """A source file could not be read or parsed as a document."""


class UnsupportedDocumentFormatError(DocumentLoadError):
    """The file extension or contents do not match the requested loader."""


class EncryptedDocumentError(DocumentLoadError):
    """A password-protected PDF cannot be read without a password."""
