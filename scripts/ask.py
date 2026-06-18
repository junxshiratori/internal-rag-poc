from pathlib import Path
import argparse
import json
import sys
from dataclasses import asdict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.chain import answer_question
from app.rag.config import settings


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ask a question using local RAG."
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
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print raw JSON response.",
    )

    args = parser.parse_args()

    result = answer_question(
        question=args.question,
        top_k=args.top_k,
    )

    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        return

    print(f"Question: {result.question}")
    print(f"Provider: {result.provider}")
    print(f"Confidence: {result.confidence:.4f}")
    print(f"Needs human review: {result.needs_human_review}")
    print("-" * 80)
    print("Answer:")
    print(result.answer)
    print("-" * 80)
    print("Sources:")

    if not result.sources:
        print("- none")
        return

    for index, source in enumerate(result.sources, start=1):
        source_dict = asdict(source)
        location = format_location(source_dict)

        print(f"[{index}] {source.file_name} {location}")
        print(f"similarity: {source.similarity}")
        print(source.text)
        print("-" * 80)


def format_location(source: dict) -> str:
    if source.get("page_number"):
        return f"p.{source['page_number']}"

    line_start = source.get("line_start")
    line_end = source.get("line_end")

    if line_start:
        if line_end and line_end != line_start:
            return f"lines {line_start}-{line_end}"

        return f"line {line_start}"

    row_number = source.get("row_number")

    if row_number:
        return f"row {row_number}"

    return ""


if __name__ == "__main__":
    main()
