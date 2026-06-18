from __future__ import annotations

from pathlib import Path
from typing import Any

import chromadb

from app.rag.config import settings
from app.rag.document import DocumentChunk, SearchResult
from app.rag.embeddings import embed_query, embed_texts


COLLECTION_METADATA = {
    "description": "Internal document chunks for RAG PoC",
    "hnsw:space": "cosine",
}


def get_chroma_client() -> chromadb.PersistentClient:
    """
    Chromaの永続化クライアントを返す。
    保存先は .env の CHROMA_PERSIST_DIR。
    """

    persist_dir = Path(settings.chroma_persist_dir)
    persist_dir.mkdir(parents=True, exist_ok=True)

    return chromadb.PersistentClient(path=str(persist_dir))


def get_collection():
    """
    Chromaコレクションを取得または作成する。
    """

    client = get_chroma_client()

    return client.get_or_create_collection(
        name=settings.chroma_collection_name,
        metadata=COLLECTION_METADATA,
    )


def reset_collection() -> None:
    """
    既存コレクションを削除して作り直す。
    開発中の再インデックス用。
    """

    client = get_chroma_client()

    try:
        client.delete_collection(name=settings.chroma_collection_name)
    except Exception:
        pass

    client.get_or_create_collection(
        name=settings.chroma_collection_name,
        metadata=COLLECTION_METADATA,
    )


def add_chunks(chunks: list[DocumentChunk], batch_size: int = 100) -> int:
    """
    チャンクをEmbedding化し、Chromaに保存する。
    """

    if not chunks:
        return 0

    collection = get_collection()
    added_count = 0

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]

        ids = [chunk.id for chunk in batch]
        documents = [chunk.text for chunk in batch]
        metadatas = [chunk.to_metadata() for chunk in batch]
        embeddings = embed_texts(documents)

        collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )

        added_count += len(batch)

    return added_count


def count_chunks() -> int:
    """
    Chromaコレクション内の件数を返す。
    """

    collection = get_collection()
    return collection.count()


def search_similar_chunks(
    question: str,
    top_k: int | None = None,
) -> list[SearchResult]:
    """
    質問文から関連チャンクを検索する。
    """

    normalized_question = question.strip()

    if not normalized_question:
        raise ValueError("question must not be empty")

    n_results = top_k or settings.top_k

    if n_results <= 0:
        raise ValueError("top_k must be greater than 0")

    collection = get_collection()

    if collection.count() == 0:
        raise ValueError(
            "Chroma collection is empty. Please run: python scripts/reindex.py"
        )

    query_embedding = embed_query(normalized_question)

    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    return parse_chroma_query_result(result)


def parse_chroma_query_result(result: dict[str, Any]) -> list[SearchResult]:
    """
    Chromaのquery結果をSearchResultへ変換する。

    Chromaのquery結果は、クエリごとに二重配列で返る。
    今回は1クエリだけなので [0] を参照する。
    """

    ids = result.get("ids", [[]])[0]
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    search_results: list[SearchResult] = []

    for item_id, document, metadata, distance in zip(
        ids,
        documents,
        metadatas,
        distances,
        strict=False,
    ):
        distance_float = float(distance)
        similarity = cosine_distance_to_similarity(distance_float)

        search_results.append(
            SearchResult(
                id=str(item_id),
                text=str(document),
                metadata=dict(metadata or {}),
                distance=distance_float,
                similarity=similarity,
            )
        )

    return search_results


def cosine_distance_to_similarity(distance: float) -> float:
    """
    cosine距離を0.0〜1.0の類似度に変換する。

    cosine distance:
        0に近いほど近い。
    similarity:
        1に近いほど近い。
    """

    similarity = 1.0 - distance

    if similarity < 0:
        return 0.0

    if similarity > 1:
        return 1.0

    return similarity
