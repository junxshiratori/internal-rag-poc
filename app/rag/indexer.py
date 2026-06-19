from dataclasses import asdict, dataclass
from typing import Any

from app.rag.chunker import chunk_documents
from app.rag.config import settings
from app.rag.loaders import load_documents
from app.rag.vectorstore import add_chunks, count_chunks, reset_collection


@dataclass
class ReindexResult:
    loaded_documents: int
    generated_chunks: int
    added_chunks: int
    collection_count: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def reindex_documents() -> ReindexResult:
    """
    data/raw/配下の資料を読み込み、チャンク化し、Chromaへ再保存する。
    """

    documents = load_documents(settings.raw_data_dir)

    chunks = chunk_documents(
        documents=documents,
        chunk_size=settings.chunk_size,
        overlap=settings.chunk_overlap,
    )

    reset_collection()
    added_count = add_chunks(chunks)

    return ReindexResult(
        loaded_documents=len(documents),
        generated_chunks=len(chunks),
        added_chunks=added_count,
        collection_count=count_chunks(),
    )
