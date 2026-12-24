# open-RAG

**A modular, open-source foundation for building production-oriented retrieval-augmented generation (RAG) applications.**

open-RAG gives developers typed building blocks they can assemble into a RAG system that fits their data, model providers, and deployment needs. Loaders, normalization, chunking, storage, retrieval, and generation remain separate so each part can be tested and replaced independently.

> **Project status:** document processing and the provider-independent embedding engine are available. The initial embedding provider runs Sentence Transformers models locally. Vector search, LLM generation, and an HTTP API are not implemented.

## Design goals

- Keep document processing and future retrieval and generation components independent.
- Use validated, typed contracts at module boundaries.
- Keep integrations replaceable and avoid requiring external services for tests.
- Preserve source IDs and metadata through document processing.
- Keep model integrations optional and inject providers through typed interfaces.
- Document supported behavior and limitations clearly.

## Architecture

```text
your application
       |
 DocumentLoader implementations ---- TextNormalizer
       |                                  |
       +----------> Document <------------+
                         |
                  CharacterChunker
                         |
                   DocumentChunk
                         |
                    EmbeddingInput
                         |
                 EmbeddingProvider
                  (optional model)
                         |
                  EmbeddingResult
                         |
        future vector storage / retrieval / generation
```

The loader protocol accepts local file paths. Built-in TXT and Markdown loaders use the Python standard library. `PDFLoader` uses the optional PyMuPDF extra. Normalization is a separate component injected into loaders, and chunking consumes the resulting `Document` without knowing about file formats or storage providers.

## Install

Python 3.12 or newer is required. For development, install the package, tests, lint tools, and PDF support:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,pdf]"
```

On macOS or Linux, use `python3.12 -m venv .venv` and `source .venv/bin/activate` for the first two commands.

Applications that do not need PDF loading can install the core package with `python -m pip install .`. Add the `pdf` extra to enable PDF loading: `python -m pip install "open-rag[pdf]"`.

The Sentence Transformers integration is optional and can be installed with `python -m pip install "open-rag[embeddings]"`. Core contracts and tests do not require that dependency. The first use of a model repository identifier may download model files; set `local_files_only=True` to require an already cached or local model directory.

PyMuPDF is available under AGPL or a commercial license. Review the [PyMuPDF license information](https://pymupdf.readthedocs.io/en/latest/about.html) for your distribution and deployment model.

## Load, normalize, and chunk a document

```python
from pathlib import Path

from open_rag import CharacterChunker, ChunkingConfig, MarkdownLoader

document = MarkdownLoader().load(Path("README.md"))
chunker = CharacterChunker(ChunkingConfig(chunk_size=800, overlap=100))

for chunk in chunker.chunk(document):
    print(chunk.source_document_id, chunk.start_char, chunk.text)
```

The Markdown loader applies the default `TextNormalizer`, which converts line endings to `\n`, normalizes Unicode to NFC, removes null characters, and trims outer whitespace. It preserves inner spaces and blank lines. TXT and Markdown files are decoded strictly as UTF-8.

## Document and chunk behavior

`Document` has a caller-provided or loader-generated ID, text, and metadata. Empty text is valid so an empty file or image-only PDF can be represented; the chunker returns no chunks for empty or whitespace-only text.

`ChunkingConfig` validates a positive character `chunk_size` and an `overlap` from zero up to, but not including, the chunk size. `CharacterChunker` moves by `chunk_size - overlap` characters. Each `DocumentChunk` carries a deterministic ID, zero-based chunk index, source document ID, source character offsets, and a copy of the document metadata.

Loader-generated document IDs are stable hashes of the format, source path, and normalized text. Pass `document_id=` when loading if your application has its own stable ID scheme. Chunk IDs include that document ID and the chunk's position and text.

## Embed chunks locally

```python
from open_rag import (
    CharacterChunker,
    EmbeddingInput,
    MarkdownLoader,
    SentenceTransformersConfig,
    SentenceTransformersProvider,
)

document = MarkdownLoader().load("README.md")
chunks = CharacterChunker().chunk(document)
provider = SentenceTransformersProvider(
    SentenceTransformersConfig(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        batch_size=16,
        device="cpu",  # Omit to let Sentence Transformers choose a device.
    )
)
embeddings = provider.embed_many([EmbeddingInput.from_chunk(chunk) for chunk in chunks])

for embedding in embeddings:
    print(embedding.document_id, embedding.chunk_id, embedding.dimensions)
```

The model name is an example setting, not a project-wide default. The model card lists `all-MiniLM-L6-v2` as Apache-2.0 licensed and describes an English-oriented 384-dimensional embedding model. Review the model card for its license, intended use, language coverage, and input length behavior before selecting it. Model licenses and capabilities vary independently of open-RAG. [Model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2).

`EmbeddingConfig` validates a positive batch size and, when set, a positive expected vector dimension. `EmbeddingInput.from_document()` and `.from_chunk()` retain the existing IDs and metadata; `embed_text()` handles one string, and `embed_many()` handles a batch in order. An empty batch returns an empty list, while blank text and malformed provider output raise validation or provider errors. Results include the source IDs and vector dimension.

## Error handling and limitations

- Loaders raise `DocumentLoadError` for missing, unreadable, invalid-encoding, or malformed input. Unsupported formats and password-protected PDFs have specific subclasses.
- PDF extraction reads embedded page text. It does not run OCR, so scanned or image-only pages produce empty text.
- Password-protected PDFs are not supported.
- Chunk sizes are measured in Unicode characters, not model tokens. A window can split a word; use a model-specific tokenizer in an application-specific chunker if token boundaries are required.
- Loader source metadata records the path passed by the caller. Pass relative paths or replace that metadata in your application if absolute paths are sensitive.
- PyMuPDF is optional and has AGPL/commercial licensing terms; see the linked license information before distributing a product that uses the PDF extra.
- Sentence Transformers is optional and runs model inference locally. Model files can be large, may be downloaded on first use unless `local_files_only=True`, and consume CPU/GPU memory. Model quality, licensing, supported languages, and truncation limits depend on the selected model. Unit tests inject a fake model and do not download weights.
- The initial Sentence Transformers adapter uses the general `encode()` method for all inputs. Some retrieval models need different prompts or routes for queries and documents; those models may need a custom adapter until task-specific methods are added to the provider contract.
- Embedding dimensions must match `expected_dimensions` when configured and remain consistent for the lifetime of a provider. open-RAG does not persist vectors or enforce compatibility with a vector database yet.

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

open-RAG is distributed under the MIT License. See [LICENSE](LICENSE). Optional dependencies retain their own licenses.
