from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.indexer import reindex_documents


def main() -> None:
    print("Reindexing documents...")

    result = reindex_documents()

    print("Done.")
    print(f"Loaded documents: {result.loaded_documents}")
    print(f"Generated chunks: {result.generated_chunks}")
    print(f"Added chunks: {result.added_chunks}")
    print(f"Chroma collection count: {result.collection_count}")


if __name__ == "__main__":
    main()
