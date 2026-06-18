from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.chunker import chunk_documents
from app.rag.config import settings
from app.rag.loaders import load_documents
from app.rag.vectorstore import add_chunks, count_chunks, reset_collection


def main() -> None:
    print("Loading documents...")
    documents = load_documents(settings.raw_data_dir)
    print(f"Loaded documents: {len(documents)}")

    print("Chunking documents...")
    chunks = chunk_documents(
        documents=documents,
        chunk_size=settings.chunk_size,
        overlap=settings.chunk_overlap,
    )
    print(f"Generated chunks: {len(chunks)}")

    print("Resetting Chroma collection...")
    reset_collection()

    print("Embedding and saving chunks to Chroma...")
    added_count = add_chunks(chunks)

    print("Done.")
    print(f"Added chunks: {added_count}")
    print(f"Chroma collection count: {count_chunks()}")


if __name__ == "__main__":
    main()
