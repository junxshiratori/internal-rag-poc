from __future__ import annotations

import csv
from pathlib import Path

from pypdf import PdfReader

from app.rag.document import Document


SUPPORTED_EXTENSIONS = {".pdf", ".md", ".markdown", ".csv"}


def load_documents(raw_data_dir: str | Path) -> list[Document]:
    """
    data/raw/配下の対応ファイルをすべて読み込み、Document形式に統一する。
    """

    raw_path = Path(raw_data_dir)

    if not raw_path.exists():
        raise FileNotFoundError(f"Raw data directory not found: {raw_path}")

    documents: list[Document] = []

    for file_path in sorted(raw_path.rglob("*")):
        if not file_path.is_file():
            continue

        if file_path.name.startswith("."):
            continue

        suffix = file_path.suffix.lower()

        if suffix not in SUPPORTED_EXTENSIONS:
            continue

        if suffix == ".pdf":
            documents.extend(load_pdf(file_path))
        elif suffix in {".md", ".markdown"}:
            documents.extend(load_markdown(file_path))
        elif suffix == ".csv":
            documents.extend(load_csv(file_path))

    return documents


def load_pdf(file_path: str | Path) -> list[Document]:
    """
    PDFをページ単位でDocument化する。
    page_numberは1始まりで保持する。
    """

    path = Path(file_path)
    documents: list[Document] = []

    reader = PdfReader(str(path))

    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = normalize_text(text)

        if not text:
            continue

        documents.append(
            Document(
                text=text,
                source=str(path),
                file_name=path.name,
                file_type="pdf",
                page_number=index,
                metadata={
                    "loader": "pypdf",
                },
            )
        )

    return documents


def load_markdown(file_path: str | Path) -> list[Document]:
    """
    Markdownを段落単位でDocument化する。
    後で根拠表示しやすいように、行番号を保持する。
    """

    path = Path(file_path)
    documents: list[Document] = []

    lines = path.read_text(encoding="utf-8").splitlines()

    buffer: list[str] = []
    line_start: int | None = None

    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()

        if not stripped:
            if buffer and line_start is not None:
                text = normalize_text("\n".join(buffer))
                documents.append(
                    Document(
                        text=text,
                        source=str(path),
                        file_name=path.name,
                        file_type="markdown",
                        line_start=line_start,
                        line_end=line_number - 1,
                        metadata={
                            "loader": "markdown",
                        },
                    )
                )

                buffer = []
                line_start = None

            continue

        if line_start is None:
            line_start = line_number

        buffer.append(line)

    if buffer and line_start is not None:
        text = normalize_text("\n".join(buffer))
        documents.append(
            Document(
                text=text,
                source=str(path),
                file_name=path.name,
                file_type="markdown",
                line_start=line_start,
                line_end=len(lines),
                metadata={
                    "loader": "markdown",
                },
            )
        )

    return documents


def load_csv(file_path: str | Path) -> list[Document]:
    """
    CSVを1行ごとにDocument化する。
    1行を1つの業務FAQや台帳レコードとして扱う想定。
    """

    path = Path(file_path)
    documents: list[Document] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        for row_index, row in enumerate(reader, start=1):
            text = csv_row_to_text(row)
            text = normalize_text(text)

            if not text:
                continue

            documents.append(
                Document(
                    text=text,
                    source=str(path),
                    file_name=path.name,
                    file_type="csv",
                    row_number=row_index,
                    line_start=row_index + 1,
                    line_end=row_index + 1,
                    metadata={
                        "loader": "csv",
                        "columns": ",".join(row.keys()),
                    },
                )
            )

    return documents


def csv_row_to_text(row: dict[str, str | None]) -> str:
    """
    CSVの1行を検索しやすいテキストに変換する。
    例: category: 勤怠 / question: 有給申請は？ / answer: ...
    """

    parts: list[str] = []

    for key, value in row.items():
        if value is None:
            continue

        value = str(value).strip()

        if not value:
            continue

        parts.append(f"{key}: {value}")

    return "\n".join(parts)


def normalize_text(text: str) -> str:
    """
    読み込み後のテキストを軽く正規化する。
    過度な正規化は、根拠表示時に元資料との差異が出るため避ける。
    """

    return text.replace("\r\n", "\n").replace("\r", "\n").strip()
