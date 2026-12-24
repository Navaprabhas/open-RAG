"""Load a local Markdown file and print its document chunks."""

from pathlib import Path

from open_rag import CharacterChunker, ChunkingConfig, MarkdownLoader


def main() -> None:
    """Run the example against this repository's README file."""
    source = Path("README.md")
    document = MarkdownLoader().load(source)
    chunker = CharacterChunker(ChunkingConfig(chunk_size=800, overlap=100))

    for chunk in chunker.chunk(document):
        print(
            f"{chunk.chunk_index}: source={chunk.source_document_id} "
            f"chars={chunk.start_char}:{chunk.end_char}"
        )
        print(chunk.text)


if __name__ == "__main__":
    main()
