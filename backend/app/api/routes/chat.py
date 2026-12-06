"""사용자 질문을 LangGraph RAG workflow에 전달하는 Chat API."""

from fastapi import APIRouter, HTTPException

from app.api.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ResponsibilityPercentages,
    SourceRef,
)
from app.services.runtime import rag_workflow


router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = rag_workflow.invoke(
            question=request.question,
            history=[message.model_dump() for message in request.messages],
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="RAG 서비스가 응답하지 않습니다.") from exc

    if result.get("status") == "no_evidence":
        message = str(result.get("message", "등록된 문서에 근거가 없습니다."))
        return ChatResponse(status="no_evidence", answer=message, message=message)

    return ChatResponse(
        status="success",
        answer=str(result.get("answer", "")),
        sources=[SourceRef(**source) for source in result.get("sources", [])],
        responsibility=(
            ResponsibilityPercentages(**result["responsibility"])
            if result.get("responsibility")
            else None
        ),
    )
