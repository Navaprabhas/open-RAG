# Changelog

Notable changes to open-RAG are recorded here. The project has not made a versioned release yet.

## Unreleased

### Added

- Provider-neutral embedding configuration, input and result models, and an `EmbeddingProvider` protocol.
- Optional Sentence Transformers support for local single-text and batched embeddings, device selection, and configurable models.
- Embedding validation for empty text, output counts, dimensions, and non-finite vector values, with source ID and metadata preservation.
- Mocked provider tests and a local embedding example that do not download model weights during tests.
- UTF-8 TXT and Markdown loaders and an optional PyMuPDF-backed PDF loader.
- A shared loader protocol, injectable text normalization, and typed document-load errors.
- Validated character chunking with overlap, deterministic chunk IDs, source offsets, and metadata preservation.
- Empty source documents are represented explicitly and yield no text chunks.
- Tests for text and PDF loading, malformed input, normalization, chunk boundaries, overlap, and invalid configuration.
- Documentation and a local example for the document-processing workflow.
