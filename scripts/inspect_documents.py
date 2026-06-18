from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.config import settings
from app.rag.loaders import load_documents


def main() -> None:
    documents = load_documents(settings.raw_data_dir)

    print(f"Loaded documents: {len(documents)}")
    print("-" * 80)

    for index, doc in enumerate(documents, start=1):
        print(f"[{index}]")
        print(f"file_name: {doc.file_name}")
        print(f"file_type: {doc.file_type}")
        print(f"page_number: {doc.page_number}")
        print(f"line_start: {doc.line_start}")
        print(f"line_end: {doc.line_end}")
        print(f"row_number: {doc.row_number}")
        print("text:")
        print(doc.text[:300])
        print("-" * 80)


if __name__ == "__main__":
    main()
