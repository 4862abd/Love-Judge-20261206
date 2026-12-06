"""검색 결과와 현재 화면의 대화 이력을 답변 Context로 구성한다."""

from typing import Any


def build_context(
    question: str,
    history: list[dict[str, str]],
    retrieved: list[dict[str, Any]],
) -> tuple[str, list[dict[str, str]]]:
    sources: list[dict[str, str]] = []
    source_blocks: list[str] = []

    for item in retrieved:
        metadata = item["metadata"]
        source = {
            "case_id": str(metadata.get("case_id", "")),
            "title": str(metadata.get("title", "")),
            "document_name": str(metadata.get("document_name", "")),
        }
        if source not in sources:
            sources.append(source)
        source_blocks.append(
            f"[출처: {source['case_id']} | {source['title']}]\n{item['text']}"
        )

    history_blocks = [
        f"{message['role']}: {message['content']}" for message in history[-20:]
    ]
    context = "\n\n".join(
        [
            "[현재 화면의 이전 대화]",
            "\n".join(history_blocks) if history_blocks else "없음",
            "[검색된 판례 Context]",
            "\n\n".join(source_blocks),
            f"[현재 질문]\n{question}",
        ]
    )
    return context, sources
