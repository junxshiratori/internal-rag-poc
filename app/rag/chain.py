from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from app.rag.config import settings
from app.rag.document import SearchResult
from app.rag.vectorstore import search_similar_chunks


CANNOT_ANSWER_MESSAGE = (
    "資料内では確認できません。必要に応じて担当者へ確認してください。"
)


@dataclass
class RAGSource:
    file_name: str
    file_type: str
    page_number: int | str
    line_start: int | str
    line_end: int | str
    row_number: int | str
    similarity: float
    distance: float
    text: str


@dataclass
class RAGAnswer:
    question: str
    answer: str
    sources: list[RAGSource]
    confidence: float
    needs_human_review: bool
    provider: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def answer_question(
    question: str,
    top_k: int | None = None,
) -> RAGAnswer:
    """
    質問に対してRAG回答を生成する。

    現在は local_extractive を使用する。
    - CSVの場合は answer: の値を抽出する
    - Markdown/PDFの場合は根拠チャンクを提示し、断定しすぎない
    - 類似度が低い場合は回答不能にする
    """

    normalized_question = question.strip()

    if not normalized_question:
        raise ValueError("question must not be empty")

    results = search_similar_chunks(
        question=normalized_question,
        top_k=top_k or settings.top_k,
    )

    if not results:
        return RAGAnswer(
            question=normalized_question,
            answer=CANNOT_ANSWER_MESSAGE,
            sources=[],
            confidence=0.0,
            needs_human_review=True,
            provider=settings.llm_provider,
        )

    top_result = results[0]
    confidence = top_result.similarity

    if confidence < settings.rag_min_similarity:
        return RAGAnswer(
            question=normalized_question,
            answer=CANNOT_ANSWER_MESSAGE,
            sources=[],
            confidence=confidence,
            needs_human_review=True,
            provider=settings.llm_provider,
        )

    eligible_results = [
        result
        for result in results
        if result.similarity >= settings.rag_min_similarity
    ][: settings.answer_source_limit]

    answer = generate_local_extractive_answer(
        question=normalized_question,
        results=eligible_results,
    )

    return RAGAnswer(
        question=normalized_question,
        answer=answer,
        sources=[to_rag_source(result) for result in eligible_results],
        confidence=confidence,
        needs_human_review=should_request_human_review(confidence, eligible_results),
        provider=settings.llm_provider,
    )


def generate_local_extractive_answer(
    question: str,
    results: list[SearchResult],
) -> str:
    """
    ローカル抽出型の回答生成。

    LLMを使わず、検索結果から回答本文を組み立てる。
    推測はせず、根拠チャンクにある内容だけを返す。
    """

    if not results:
        return CANNOT_ANSWER_MESSAGE

    top_result = results[0]

    if top_result.file_type == "csv":
        answer = extract_csv_answer(top_result.text)

        if answer:
            return answer

    if len(results) == 1:
        return (
            "資料内では、以下の記載が確認できます。\n\n"
            f"{top_result.text}\n\n"
            "この内容を根拠に判断してください。"
        )

    snippets = "\n\n".join(
        f"- {result.text}"
        for result in results
    )

    return (
        "資料内では、以下の関連記載が確認できます。\n\n"
        f"{snippets}\n\n"
        "上記の範囲を根拠として確認してください。"
    )


def extract_csv_answer(text: str) -> str:
    """
    CSV由来チャンクから answer: の値を抽出する。
    """

    for line in text.splitlines():
        stripped = line.strip()

        if stripped.startswith("answer:"):
            return stripped.replace("answer:", "", 1).strip()

    return ""


def to_rag_source(result: SearchResult) -> RAGSource:
    """
    SearchResultをAPIレスポンス向けのSource形式へ変換する。
    """

    return RAGSource(
        file_name=result.file_name,
        file_type=result.file_type,
        page_number=result.page_number,
        line_start=result.line_start,
        line_end=result.line_end,
        row_number=result.row_number,
        similarity=round(result.similarity, 4),
        distance=round(result.distance, 4),
        text=result.text,
    )


def should_request_human_review(
    confidence: float,
    results: list[SearchResult],
) -> bool:
    """
    有人確認が必要かを判定する。

    local_extractiveでは、類似度が高いFAQ回答以外は安全寄りに判定する。
    """

    if confidence < 0.70:
        return True

    if not results:
        return True

    top_result = results[0]

    if top_result.file_type != "csv":
        return True

    return False
