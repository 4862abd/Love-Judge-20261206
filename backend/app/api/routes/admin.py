"""인증 없는 MVP 관리자 인덱싱 API."""

from fastapi import APIRouter, HTTPException

from app.api.schemas.admin import IndexResponse, IndexStatusResponse
from app.services.runtime import indexing_service


router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/index", response_model=IndexResponse)
def index_document() -> IndexResponse:
    try:
        result = indexing_service.index()
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="문서 적재 중 오류가 발생했습니다.") from exc

    return IndexResponse(
        status=str(result["status"]),
        document_name=result.get("document_name"),
        chunk_count=int(result.get("chunk_count", 0)),
        message=str(result.get("message", "")),
    )


@router.get("/index-status", response_model=IndexStatusResponse)
def index_status() -> IndexStatusResponse:
    result = indexing_service.get_status()
    return IndexStatusResponse(
        status=str(result["status"]),
        document_name=result.get("document_name"),
        chunk_count=int(result.get("chunk_count", 0)),
        message=result.get("message"),
        updated_at=result.get("updated_at"),
    )
