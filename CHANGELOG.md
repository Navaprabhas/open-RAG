# Changelog

Notable changes to open-RAG are recorded here. The project has not made a versioned release yet.

## Unreleased

### Added

- UTF-8 TXT and Markdown loaders and an optional PyMuPDF-backed PDF loader.
- A shared loader protocol, injectable text normalization, and typed document-load errors.
- Validated character chunking with overlap, deterministic chunk IDs, source offsets, and metadata preservation.
- Empty source documents are represented explicitly and yield no text chunks.
- Tests for text and PDF loading, malformed input, normalization, chunk boundaries, overlap, and invalid configuration.
- Documentation and a local example for the document-processing workflow.
