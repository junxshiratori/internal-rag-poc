from fastapi import FastAPI

app = FastAPI(
    title="Internal RAG Search PoC",
    description="社内資料RAG検索PoC API",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "internal-rag-poc",
        "version": "0.1.0",
    }
