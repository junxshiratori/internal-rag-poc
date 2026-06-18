import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    llm_provider: str = os.getenv("LLM_PROVIDER", "local_extractive")
    embedding_provider: str = os.getenv("EMBEDDING_PROVIDER", "local")

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_chat_model: str = os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-mini")
    openai_embedding_model: str = os.getenv(
        "OPENAI_EMBEDDING_MODEL",
        "text-embedding-3-small",
    )

    local_embedding_model: str = os.getenv(
        "LOCAL_EMBEDDING_MODEL",
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    )

    chroma_persist_dir: str = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma")
    chroma_collection_name: str = os.getenv(
        "CHROMA_COLLECTION_NAME",
        "internal_docs",
    )

    raw_data_dir: str = os.getenv("RAW_DATA_DIR", "./data/raw")

    chunk_size: int = int(os.getenv("CHUNK_SIZE", "800"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "120"))
    top_k: int = int(os.getenv("TOP_K", "5"))

    rag_min_similarity: float = float(os.getenv("RAG_MIN_SIMILARITY", "0.55"))
    answer_source_limit: int = int(os.getenv("ANSWER_SOURCE_LIMIT", "3"))


settings = Settings()
