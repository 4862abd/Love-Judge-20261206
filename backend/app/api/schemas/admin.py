"""관리자 인덱싱 API 스키마."""

from pydantic import BaseModel, Field


class IndexResponse(BaseModel):
    status: str
    document_name: str | None = None
    chunk_count: int = 0
    message: str


class IndexStatusResponse(BaseModel):
    status: str
    document_name: str | None = None
    chunk_count: int = 0
    message: str | None = None
    updated_at: str | None = None
