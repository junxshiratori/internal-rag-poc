from __future__ import annotations

from functools import lru_cache

from openai import OpenAI
from sentence_transformers import SentenceTransformer

from app.rag.config import settings


def get_openai_client() -> OpenAI:
    """
    OpenAIクライアントを生成する。
    APIキーは .env の OPENAI_API_KEY から読み込む。
    """

    if not settings.openai_api_key:
        raise ValueError(
            "OPENAI_API_KEY is not set. Please set it in your .env file."
        )

    return OpenAI(api_key=settings.openai_api_key)


@lru_cache(maxsize=1)
def get_local_embedding_model() -> SentenceTransformer:
    """
    ローカルEmbeddingモデルを読み込む。
    初回実行時にモデルがダウンロードされる。
    """

    return SentenceTransformer(settings.local_embedding_model)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    テキスト配列をEmbeddingベクトル配列に変換する。

    EMBEDDING_PROVIDER=local:
        sentence-transformers をローカル実行する。

    EMBEDDING_PROVIDER=openai:
        OpenAI Embedding APIを使う。
    """

    if not texts:
        return []

    provider = settings.embedding_provider.lower()

    if provider == "local":
        return embed_texts_local(texts)

    if provider == "openai":
        return embed_texts_openai(texts)

    raise ValueError(f"Unsupported EMBEDDING_PROVIDER: {settings.embedding_provider}")


def embed_texts_local(texts: list[str]) -> list[list[float]]:
    """
    sentence-transformersでローカルEmbeddingを生成する。
    """

    model = get_local_embedding_model()

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return embeddings.tolist()


def embed_texts_openai(texts: list[str]) -> list[list[float]]:
    """
    OpenAI Embedding APIでEmbeddingを生成する。
    """

    client = get_openai_client()

    response = client.embeddings.create(
        model=settings.openai_embedding_model,
        input=texts,
    )

    return [item.embedding for item in response.data]


def embed_query(query: str) -> list[float]:
    """
    検索クエリをEmbeddingベクトルに変換する。
    Phase 5の検索で使用する。
    """

    if not query.strip():
        raise ValueError("query must not be empty")

    return embed_texts([query])[0]
