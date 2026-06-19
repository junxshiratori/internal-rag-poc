from fastapi import FastAPI, HTTPException

from app.rag.chain import answer_question
from app.rag.indexer import reindex_documents
from app.schemas import AskRequest, AskResponse, HealthResponse, ReindexResponse

app = FastAPI(
    title="Internal RAG Search PoC",
    description="社内資料RAG検索PoC API",
    version="0.1.0",
)


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="internal-rag-poc",
        version="0.1.0",
    )


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> dict:
    """
    質問に対してRAG回答を返す。
    """

    try:
        result = answer_question(
            question=request.question,
            top_k=request.top_k,
        )
        return result.to_dict()

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to answer question: {error}",
        ) from error


@app.post("/reindex", response_model=ReindexResponse)
def reindex() -> ReindexResponse:
    """
    data/raw/ の資料を再読み込みしてChromaへ保存する。
    PoC用の簡易エンドポイント。
    """

    try:
        result = reindex_documents()

        return ReindexResponse(
            status="ok",
            loaded_documents=result.loaded_documents,
            generated_chunks=result.generated_chunks,
            added_chunks=result.added_chunks,
            collection_count=result.collection_count,
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to reindex documents: {error}",
        ) from error
