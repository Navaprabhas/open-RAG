# open-RAG

**A modular, open-source foundation for building production-oriented retrieval-augmented generation (RAG) applications.**

open-RAG is intended to give developers small, well-defined building blocks they can assemble into a RAG system that fits their data, model providers, and deployment needs. The project favors explicit interfaces, typed data, and replaceable integrations over a single opaque pipeline.

> **Project status:** early foundation. The current release contains a validated document data model and development tooling. It does not yet ingest files, create embeddings, search a vector store, call a language model, or expose an HTTP API.

## Design goals

- Keep ingestion, document processing, embedding, storage, retrieval, and generation as separate concerns.
- Use typed, validated data contracts at module boundaries.
- Keep the core small and make provider integrations optional.
- Make behavior testable without external services or credentials.
- Document trade-offs and provide examples developers can learn from.

## Architecture

The intended direction is a set of modules connected by explicit contracts:

```text
your application
       |
  optional API layer (FastAPI integration planned)
       |
  RAG orchestration (planned)
    /       |        \
ingestion retrieval generation (planned)
    |         |         |
documents  vector-store  model-provider adapters (planned)
           adapters
```

The initial source tree starts with `open_rag.core` for shared contracts. Future modules can be added when there is real behavior and a tested interface to put in them; no placeholder integrations are shipped.

The current package layout is:

```text
src/open_rag/
├── __init__.py          # Small public import surface
├── py.typed             # Marks the package as typed for type checkers
└── core/
    ├── __init__.py      # Exposes shared core contracts
    └── models.py        # Pydantic data models
tests/
└── test_document.py     # Document validation tests
```

## Current functionality

`open_rag.core.Document` stores a non-blank document ID, non-blank text, and optional metadata. Pydantic validates input and rejects unexpected fields. It is a data contract only; it does not split, embed, index, or retrieve documents.

```python
from open_rag import Document

document = Document(
    id="handbook-001",
    text="Support is available Monday through Friday.",
    metadata={"source": "handbook.md", "section": "Support"},
)

print(document.text)
```

`id` is supplied by the caller so an application can keep its own stable identifiers. `text` contains the source text, and `metadata` is a dictionary for source details such as a file name or section. Pydantic checks these values when a `Document` is created. A field validator rejects IDs and text made only of whitespace while keeping the original text unchanged. `default_factory=dict` gives each document its own empty metadata dictionary, and `extra="forbid"` catches misspelled or unsupported fields instead of silently accepting them.

## Requirements

- Python 3.12 or newer
- pip

FastAPI is intentionally not a dependency yet. It can be added with the API integration when that feature is implemented.

## Install for development

From the repository root, create and activate a virtual environment, then install the package and development tools:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

On macOS or Linux, use `python3.12 -m venv .venv` and `source .venv/bin/activate` for the first two commands.

## Run checks

```bash
python -m pytest
ruff check .
ruff format --check .
```

To apply Ruff formatting locally, run `ruff format .`.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow and [SECURITY.md](SECURITY.md) for vulnerability reporting. The [ROADMAP.md](ROADMAP.md) tracks planned work.

## License

open-RAG is distributed under the MIT License. See [LICENSE](LICENSE).
