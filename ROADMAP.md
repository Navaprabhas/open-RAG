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

## Embedding engine — implemented

- [x] Define validated provider-neutral embedding inputs, results, configuration, and a provider protocol.
- [x] Add batch and single-text embedding with ID, source document ID, and metadata preservation.
- [x] Validate non-empty finite vectors, vector dimensions, and provider output counts.
- [x] Add an optional local Sentence Transformers provider with model, device, and batch settings.
- [x] Cover provider behavior with injected fake models and no model downloads in unit tests.

The initial provider does not manage model files, choose a model for a task, or persist embeddings. Model quality and license terms remain model-specific.

Potential follow-up: add explicit query/document embedding modes for models that use different prompts or routes for each input role.

## Core RAG building blocks — planned

- [ ] Define provider-neutral vector-store protocol and validated storage contracts.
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
