# ❤️ 연애법정 시시비비 챗봇

지정된 연애 사례집을 검색해 연인 간 다툼의 시시비비를 가볍게 정리하고 참고 출처를 제공하는 RAG 챗봇 프로젝트입니다.

현재 MVP는 Chat API, LangGraph RAG workflow, 관리자 문서 적재, 메모리 ChromaDB, React Chat UI가 연결된 상태입니다.

## 기준 문서

- 요구사항: `requirements.md`
- 기능 분해: `function-breakdown.md`
- 1차 MVP: `mvp-plan.md`
- RAG 지식 문서: `docs/연애법정_가상판례집_모음_정리.md`

## 기술 구조

- Frontend: React + Vite + TypeScript
- Backend: Python + FastAPI
- RAG Workflow: LangGraph
- Embedding·LLM: OpenAI API, Embedding Model은 `.env`, LLM은 `gpt-6-luna`
- VectorDB: 메모리 기반 ChromaDB
- Chunking: tiktoken 기준 120토큰, overlap 0
- 대화 이력: 현재 화면의 `messages`를 매 요청에 전달하며 영구 저장하지 않음

## 폴더 구조

```text
backend/app/
├── api/                  # Chat API와 요청·응답 계약
├── config/               # 환경변수와 설정
├── document_processing/  # Loader, Chunking, Embedding
├── prompts/              # RAG Prompt
├── rag/                  # Retriever, Context, LLM 흐름
└── vector_db/            # ChromaDB 저장·검색

frontend/                 # Chat UI 정적 골격
```

## 환경 변수

백엔드는 프로젝트 루트의 `.env`를 자동으로 읽습니다. 현재 사용하는 변수는 다음과 같습니다.

- `OPENAI_API_KEY`: 사용자가 직접 입력하는 OpenAI API Key
- `OPENAI_EMBEDDING_MODEL`: 문서·질문 Embedding Model
- `LLM_MODEL`: 답변 생성에 사용할 LLM 모델
- `CHROMA_PERSIST_DIRECTORY`: ChromaDB 저장 경로
- `RAG_DOCUMENT_PATH`: 지정 RAG 문서 경로
- `BACKEND_HOST`, `BACKEND_PORT`: 백엔드 실행 설정
- `FRONTEND_API_BASE_URL`: Frontend가 호출할 Chat API 주소

`.env.example`은 위 변수의 양식만 제공하며 실제 API Key는 저장하지 않습니다. OpenAI API Key는 사용자가 `.env`에 직접 입력해야 합니다.

## 실행

Backend:

```powershell
cd backend
..\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

관리자 탭에서 먼저 문서 적재를 실행한 후 채팅 탭에서 질문합니다. 메모리 ChromaDB이므로 Backend를 재시작하면 다시 문서를 적재해야 합니다.
