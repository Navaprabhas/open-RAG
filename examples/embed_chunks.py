"""Load and embed README chunks with a local Sentence Transformers model.

Install the optional integration with ``python -m pip install 'open-rag[embeddings]'``.
The first use of the model repository may download its model files.
"""

from pathlib import Path

from open_rag import (
    CharacterChunker,
    EmbeddingInput,
    MarkdownLoader,
    SentenceTransformersConfig,
    SentenceTransformersProvider,
)


def main() -> None:
    """Embed this repository's README and print vector/source details."""
    readme_path = Path(__file__).resolve().parents[1] / "README.md"
    document = MarkdownLoader().load(readme_path)
    chunks = CharacterChunker().chunk(document)
    provider = SentenceTransformersProvider(
        SentenceTransformersConfig(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            batch_size=16,
            device="cpu",
        )
    )

    results = provider.embed_many([EmbeddingInput.from_chunk(chunk) for chunk in chunks])
    for result in results:
        print(
            f"document={result.document_id} chunk={result.chunk_id} dimensions={result.dimensions}"
        )


if __name__ == "__main__":
    main()
