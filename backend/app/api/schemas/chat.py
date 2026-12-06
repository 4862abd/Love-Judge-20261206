"""Chat API 요청·응답 스키마."""

from typing import Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator
from typing_extensions import Annotated


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class SourceRef(BaseModel):
    case_id: str
    title: str
    document_name: str


class ResponsibilityPercentages(BaseModel):
    a: int = Field(ge=0, le=100)
    b: int = Field(ge=0, le=100)

    @model_validator(mode="after")
    def validate_total(self) -> "ResponsibilityPercentages":
        if self.a + self.b != 100:
            raise ValueError("A와 B의 비율 합계는 100이어야 합니다.")
        return self


class ChatRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    messages: list[ChatMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    status: Literal["success", "no_evidence"]
    answer: str
    sources: list[SourceRef] = Field(default_factory=list)
    responsibility: ResponsibilityPercentages | None = None
    message: str | None = None
