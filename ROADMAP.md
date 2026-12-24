# Roadmap

This roadmap describes direction, not delivery dates. Each feature should have a clear contract, documentation, and tests before it is presented as usable.

## Foundation — in progress

- [x] Establish the Python package, documentation, and CI checks.
- [x] Add the first validated `Document` data contract.
- [ ] Gather contributor feedback on core names and public interfaces.

## Document engine — implemented

- [x] Add a common loader protocol with TXT, Markdown, and optional PyMuPDF-backed PDF loaders.
- [x] Normalize Unicode and line endings in a separate, injectable component.
- [x] Add validated character chunking with overlap, deterministic IDs, source offsets, and metadata preservation.
- [x] Cover empty documents, malformed files, loader errors, and invalid chunk settings with tests.

Future document-engine work may add page-level PDF references, OCR adapters, and configurable semantic or token-aware chunkers behind separate interfaces.

## Core RAG building blocks — planned

- [ ] Define document and chunk contracts, including metadata and provenance expectations.
- [ ] Add ingestion and chunking interfaces with deterministic, testable behavior.
- [ ] Define embedding and vector-store protocols without requiring a specific vendor.
- [ ] Implement retrieval primitives and configurable result models.
- [ ] Add generation interfaces that keep prompt construction and model providers replaceable.

## Application integration — planned

- [ ] Add an optional FastAPI integration after the core contracts stabilize.
- [ ] Provide examples that use local fixtures and do not require credentials.
- [ ] Document configuration, observability, error handling, and deployment guidance.

## Quality and ecosystem — planned

- [ ] Add evaluation utilities and repeatable quality checks.
- [ ] Review compatibility, dependency, and security policies as integrations arrive.
- [ ] Publish versioned releases once the public API is useful and stable enough to support.

Open an issue to discuss a proposal or contribute to an item. Roadmap items may change as the project and community develop.
