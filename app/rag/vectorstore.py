from __future__ import annotations

from pathlib import Path

import chromadb
from chromadb.errors import NotFoundError

from app.rag.config import settings
from app.rag.document import DocumentChunk
from app.rag.embeddings import embed_texts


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
        metadata={
            "description": "Internal document chunks for RAG PoC",
        },
    )


def reset_collection() -> None:
    """
    既存コレクションを削除して作り直す。
    開発中の再インデックス用。
    """

    client = get_chroma_client()

    try:
        client.delete_collection(name=settings.chroma_collection_name)
    except NotFoundError:
        pass

    client.get_or_create_collection(
        name=settings.chroma_collection_name,
        metadata={
            "description": "Internal document chunks for RAG PoC",
        },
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
