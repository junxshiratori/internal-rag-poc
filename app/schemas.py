from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="質問文")
    top_k: int | None = Field(default=None, ge=1, le=20, description="検索件数")


class SourceResponse(BaseModel):
    file_name: str
    file_type: str
    page_number: int | str
    line_start: int | str
    line_end: int | str
    row_number: int | str
    similarity: float
    distance: float
    text: str


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceResponse]
    confidence: float
    needs_human_review: bool
    provider: str


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class ReindexResponse(BaseModel):
    status: str
    loaded_documents: int
    generated_chunks: int
    added_chunks: int
    collection_count: int
