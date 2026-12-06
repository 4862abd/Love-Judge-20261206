"""OpenAI API의 gpt-6-luna를 사용한 답변 생성."""

import re

from openai import OpenAI

from app.config.settings import settings
from app.prompts.rag_prompt import SYSTEM_PROMPT


class LLMService:
    def __init__(self) -> None:
        self.client: OpenAI | None = None

    def _get_client(self) -> OpenAI:
        if self.client is None:
            self.client = OpenAI(api_key=settings.require_openai_api_key())
        return self.client

    def generate(self, question: str, context: str, history: list[dict[str, str]]) -> str:
        messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(history[-20:])
        messages.append(
            {
                "role": "user",
                "content": f"질문에 답하세요.\n\n{context}\n\n질문: {question}",
            }
        )
        response = self._get_client().chat.completions.create(
            model=settings.llm_model,
            messages=messages,
        )
        answer = response.choices[0].message.content
        if not answer:
            raise RuntimeError("LLM이 빈 답변을 반환했습니다.")
        return answer.strip()


def extract_responsibility(answer: str) -> dict[str, int] | None:
    """LLM 답변의 고정된 A/B 책임 비율 표현을 구조화한다."""
    match = re.search(
        r"책임\s*비율\s*[:：]?\s*A\s*([0-9]{1,3})\s*%\s*[,，/]\s*B\s*([0-9]{1,3})\s*%",
        answer,
        flags=re.IGNORECASE,
    )
    if not match:
        return None

    a, b = int(match.group(1)), int(match.group(2))
    if a < 0 or b < 0 or a > 100 or b > 100 or a + b != 100:
        return None
    return {"a": a, "b": b}
