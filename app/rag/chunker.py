from __future__ import annotations

import hashlib

from app.rag.document import Document, DocumentChunk


DEFAULT_SEPARATORS = ["\n\n", "\n", "。", "、", " "]


def chunk_documents(
    documents: list[Document],
    chunk_size: int,
    overlap: int,
) -> list[DocumentChunk]:
    """
    Documentのリストをチャンク分割する。
    """

    validate_chunk_settings(chunk_size=chunk_size, overlap=overlap)

    chunks: list[DocumentChunk] = []

    for doc in documents:
        split_results = split_text(
            text=doc.text,
            chunk_size=chunk_size,
            overlap=overlap,
        )

        for chunk_index, split_result in enumerate(split_results):
            chunk_text, char_start, char_end = split_result

            line_start, line_end = estimate_line_range(
                document=doc,
                char_start=char_start,
                char_end=char_end,
            )

            chunk_id = build_chunk_id(
                source=doc.source,
                chunk_index=chunk_index,
                char_start=char_start,
                char_end=char_end,
                text=chunk_text,
            )

            chunks.append(
                DocumentChunk(
                    id=chunk_id,
                    text=chunk_text,
                    source=doc.source,
                    file_name=doc.file_name,
                    file_type=doc.file_type,
                    page_number=doc.page_number,
                    line_start=line_start,
                    line_end=line_end,
                    row_number=doc.row_number,
                    chunk_index=chunk_index,
                    char_start=char_start,
                    char_end=char_end,
                    metadata={
                        **doc.metadata,
                        "chunk_size": chunk_size,
                        "chunk_overlap": overlap,
                    },
                )
            )

    return chunks


def validate_chunk_settings(chunk_size: int, overlap: int) -> None:
    """
    チャンク設定の妥当性を確認する。
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0:
        raise ValueError("overlap must be greater than or equal to 0")

    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")


def split_text(
    text: str,
    chunk_size: int,
    overlap: int,
) -> list[tuple[str, int, int]]:
    """
    テキストをチャンク分割する。

    戻り値:
        [(chunk_text, char_start, char_end), ...]
    """

    normalized_text = text.strip()

    if not normalized_text:
        return []

    if len(normalized_text) <= chunk_size:
        return [(normalized_text, 0, len(normalized_text))]

    results: list[tuple[str, int, int]] = []
    text_length = len(normalized_text)
    start = 0

    while start < text_length:
        max_end = min(start + chunk_size, text_length)

        if max_end >= text_length:
            end = text_length
        else:
            end = find_split_position(
                text=normalized_text,
                start=start,
                max_end=max_end,
                min_end=start + max(chunk_size // 2, 1),
            )

        raw_chunk = normalized_text[start:end]
        leading_spaces = len(raw_chunk) - len(raw_chunk.lstrip())
        trailing_spaces = len(raw_chunk.rstrip())

        actual_start = start + leading_spaces
        actual_end = start + trailing_spaces
        chunk_text = normalized_text[actual_start:actual_end].strip()

        if chunk_text:
            results.append((chunk_text, actual_start, actual_end))

        if end >= text_length:
            break

        next_start = max(end - overlap, 0)

        if next_start <= start:
            next_start = end

        start = next_start

    return results


def find_split_position(
    text: str,
    start: int,
    max_end: int,
    min_end: int,
) -> int:
    """
    日本語資料を想定し、改行・句点・読点・空白の近くで分割する。
    適切な区切りがなければ max_end で分割する。
    """

    search_area = text[start:max_end]

    best_position: int | None = None

    for separator in DEFAULT_SEPARATORS:
        position = search_area.rfind(separator)

        if position == -1:
            continue

        candidate = start + position + len(separator)

        if candidate < min_end:
            continue

        if best_position is None or candidate > best_position:
            best_position = candidate

    return best_position if best_position is not None else max_end


def estimate_line_range(
    document: Document,
    char_start: int,
    char_end: int,
) -> tuple[int | None, int | None]:
    """
    元Documentに行番号がある場合、チャンクの行番号範囲を推定する。

    Markdown:
        チャンク内の改行数から行番号を推定する。

    CSV:
        1レコードを複数行テキストに変換しているため、
        内部テキストの改行をCSVの物理行として数えない。
        CSVでは元のline_start / line_endをそのまま返す。

    PDF:
        ページ番号を根拠に使うため、行番号はNoneでよい。
    """

    if document.line_start is None:
        return None, None

    if document.file_type == "csv" or document.row_number is not None:
        return document.line_start, document.line_end

    text_before_chunk = document.text[:char_start]
    chunk_text = document.text[char_start:char_end]

    line_offset_start = text_before_chunk.count("\n")
    line_offset_end = line_offset_start + chunk_text.count("\n")

    line_start = document.line_start + line_offset_start
    line_end = document.line_start + line_offset_end

    return line_start, line_end


def build_chunk_id(
    source: str,
    chunk_index: int,
    char_start: int,
    char_end: int,
    text: str,
) -> str:
    """
    チャンクの一意IDを生成する。
    """

    raw_id = f"{source}:{chunk_index}:{char_start}:{char_end}:{text}"
    return hashlib.sha1(raw_id.encode("utf-8")).hexdigest()
