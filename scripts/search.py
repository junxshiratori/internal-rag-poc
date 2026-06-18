from pathlib import Path
import argparse
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.config import settings
from app.rag.vectorstore import count_chunks, search_similar_chunks


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Search similar document chunks from Chroma."
    )
    parser.add_argument(
        "question",
        type=str,
        help="Question text.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=settings.top_k,
        help="Number of search results.",
    )

    args = parser.parse_args()

    print(f"Chroma collection count: {count_chunks()}")
    print(f"Question: {args.question}")
    print(f"top_k: {args.top_k}")
    print("-" * 80)

    results = search_similar_chunks(
        question=args.question,
        top_k=args.top_k,
    )

    if not results:
        print("No results found.")
        return

    for index, result in enumerate(results, start=1):
        print(f"[{index}]")
        print(f"id: {result.id}")
        print(f"similarity: {result.similarity:.4f}")
        print(f"distance: {result.distance:.4f}")
        print(f"file_name: {result.file_name}")
        print(f"file_type: {result.file_type}")
        print(f"page_number: {result.page_number}")
        print(f"line_start: {result.line_start}")
        print(f"line_end: {result.line_end}")
        print(f"row_number: {result.row_number}")
        print("text:")
        print(result.text)
        print("-" * 80)


if __name__ == "__main__":
    main()
