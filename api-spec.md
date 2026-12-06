# API 명세서

## Chat API

| 항목 | 내용 |
| --- | --- |
| API 이름 | 연애법정 RAG Chat API |
| Method | `POST` |
| Endpoint | `/api/chat` |
| 설명 | 질문과 현재 화면 대화 이력을 LangGraph RAG workflow로 처리한다. |
| 성공 상태 코드 | `200 OK` |
| 실패 상태 코드 | `422`, `502`, `503` |

### Request Body

```json
{
  "question": "연락 없이 약속에 세 시간 늦은 경우 누가 더 책임이 큰가요?",
  "messages": [
    {"role": "user", "content": "약속에 늦은 사건이 궁금해요."},
    {"role": "assistant", "content": "관련 판례를 찾아볼게요."}
  ]
}
```

### Response Body

```json
{
  "status": "success",
  "answer": "...",
  "sources": [
    {
      "case_id": "2026-식탐-01",
      "title": "연락 없는 장시간 지각 및 데이트 시간 침해 사건",
      "document_name": "연애법정_가상판례집_모음_정리.md"
    }
  ],
  "message": null
}
```

## 관리자 문서 적재 API

| Method | Endpoint | 설명 |
| --- | --- | --- |
| `POST` | `/api/admin/index` | 지정 문서를 120토큰·overlap 0으로 Chunking하고 OpenAI Embedding 후 메모리 ChromaDB에 적재한다. |
| `GET` | `/api/admin/index-status` | 현재 인덱싱 상태와 Chunk 수를 반환한다. |

관리자 인증은 현재 MVP 범위에 포함하지 않는다. 메모리 ChromaDB이므로 Backend 재시작 후 관리자 적재를 다시 실행해야 한다.

## 관련 파일

| 역할 | 파일 |
| --- | --- |
| Chat Router | `backend/app/api/routes/chat.py` |
| Admin Router | `backend/app/api/routes/admin.py` |
| Schema | `backend/app/api/schemas/chat.py`, `admin.py` |
| RAG Workflow | `backend/app/rag/workflow.py` |

