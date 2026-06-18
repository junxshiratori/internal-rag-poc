from pathlib import Path
import argparse
import sys
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.chunker import chunk_documents
from app.rag.config import settings
from app.rag.loaders import load_documents


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Load documents and inspect chunking results."
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=settings.chunk_size,
        help="Chunk size in characters.",
    )
    parser.add_argument(
        "--overlap",
        type=int,
        default=settings.chunk_overlap,
        help="Chunk overlap in characters.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of chunks to print.",
    )

    args = parser.parse_args()

    documents = load_documents(settings.raw_data_dir)
    chunks = chunk_documents(
        documents=documents,
        chunk_size=args.chunk_size,
        overlap=args.overlap,
    )

    print(f"Loaded documents: {len(documents)}")
    print(f"Generated chunks: {len(chunks)}")
    print(f"chunk_size: {args.chunk_size}")
    print(f"overlap: {args.overlap}")
    print("-" * 80)

    counts = Counter(chunk.file_name for chunk in chunks)

    print("Chunks by file:")
    for file_name, count in counts.items():
        print(f"- {file_name}: {count}")

    print("-" * 80)

    for index, chunk in enumerate(chunks[: args.limit], start=1):
        print(f"[{index}]")
        print(f"id: {chunk.id}")
        print(f"file_name: {chunk.file_name}")
        print(f"file_type: {chunk.file_type}")
        print(f"chunk_index: {chunk.chunk_index}")
        print(f"page_number: {chunk.page_number}")
        print(f"line_start: {chunk.line_start}")
        print(f"line_end: {chunk.line_end}")
        print(f"row_number: {chunk.row_number}")
        print(f"char_start: {chunk.char_start}")
        print(f"char_end: {chunk.char_end}")
        print("text:")
        print(chunk.text[:500])
        print("-" * 80)


if __name__ == "__main__":
    main()
