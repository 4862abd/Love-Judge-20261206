# 프로젝트 구조 설계서

## 1. 기준과 범위

- 기준 요구사항: `requirements.md`
- 기준 기능 분해: `function-breakdown.md`
- 기준 MVP: `mvp-plan.md`
- 기준 RAG 데이터: `docs/연애법정_가상판례집_모음_정리.md`
- 범위: React Chat UI·관리자 페이지, FastAPI Chat/Admin API, 문서 처리, LangGraph RAG 서비스, 메모리 ChromaDB, RAG Prompt, 환경 설정
- 제외: 로그인·관리자 인증, 외부 실시간 데이터 연동, 추가 데이터 생성
- 기술 선택: React + Vite + TypeScript, Python + FastAPI, LangGraph, OpenAI API, gpt-6-luna, tiktoken, 메모리 ChromaDB
- 환경변수 기준: 프로젝트 루트 `.env`의 현재 양식(`OPENAI_API_KEY`, `OPENAI_EMBEDDING_MODEL`, `LLM_MODEL`, `CHROMA_PERSIST_DIRECTORY`, `RAG_DOCUMENT_PATH`, `BACKEND_HOST`, `BACKEND_PORT`, `FRONTEND_API_BASE_URL`)

현재 구조는 위 기술 스택의 최소 실행 단위를 포함한다. LLM 호출은 OpenAI API의 `LLM_MODEL` 설정을 사용하고, 관리자 인덱싱은 인증 없이 제공한다.

## 2. 기능과 모듈

| F-ID / R-ID | 모듈·파일 | 책임 | 의존성 | T-ID |
| --- | --- | --- | --- | --- |
| F-01 / R-02~R-05, R-07 | `frontend/src/App.tsx`, `frontend/src/components/ChatPage.tsx` | React 채팅 화면에서 질문·현재 화면 대화·답변·출처를 관리한다. | F-02 Chat API | T-02~T-07 |
| F-02 / R-02~R-07 | `backend/app/api/routes/chat.py`, `backend/app/api/schemas/chat.py` | 질문·messages 요청을 검증하고 LangGraph RAG 흐름을 호출한다. | F-05, F-07~F-11 | T-02~T-07 |
| F-03 / R-01 | `backend/app/document_processing/loader.py` | 지정 Markdown 문서를 읽는 위치를 제공한다. | `RAG_DOCUMENT_PATH` | T-01 |
| F-04 / R-01, R-08 | `backend/app/document_processing/chunking.py` | tiktoken으로 120토큰·overlap 0 Chunk를 생성한다. | Loader 출력, Embedding 모델 | T-01, T-08 |
| F-05 / R-01~R-02 | `backend/app/document_processing/embedding.py` | OpenAI API 기반 Embedding 처리를 둘 위치를 제공한다. | `OPENAI_API_KEY`, Embedding 설정 | T-01, T-02 |
| F-06 / R-01~R-02, R-08 | `backend/app/vector_db/chroma_store.py` | 메모리 ChromaDB 저장·검색을 담당한다. | Embedding 출력 | T-01, T-02, T-08 |
| F-07 / R-02~R-05 | `backend/app/rag/retriever.py` | 질문과 관련된 Chunk 검색을 둘 위치를 제공한다. | Embedding, ChromaDB | T-02, T-03, T-05 |
| F-08 / R-03, R-05, R-06 | `backend/app/rag/context.py`, `backend/app/prompts/rag_prompt.md` | 검색 Chunk를 Context로 구성하고 답변 제한 조건을 관리한다. | Retriever 출력, Prompt 문서 | T-03, T-05, T-06 |
| F-09 / R-03, R-05, R-06, R-07 | `backend/app/rag/llm.py`, `backend/app/rag/workflow.py` | LangGraph 상태의 Context·messages를 gpt-6-luna에 전달한다. | Context, 대화 이력, LLM 설정 | T-03, T-05~T-07 |
| F-10 / R-04 | `backend/app/api/routes/chat.py`, `frontend/index.html` | 검색 결과의 사건 번호·사건명·문서명을 최종 응답에 연결한다. | 검색 출처 메타데이터 | T-04 |
| F-11 / R-02, R-05, R-06 | `backend/app/api/schemas/chat.py`, Chat UI 파일 | 입력 오류·근거 부족·연동 오류 상태를 표현한다. | 각 처리 모듈의 상태 | T-02, T-05, T-06 |
| F-12 / R-08 | `backend/app/api/routes/admin.py`, `frontend/src/components/AdminPage.tsx` | 문서 적재·재적재와 상태 확인을 연결한다. | 지정 문서 경로 | T-08 |

## 3. 폴더와 파일 구조

```text
Love-Source-20261206/
├── .env.example
├── .gitignore
├── README.md
├── requirements.md
├── function-breakdown.md
├── mvp-plan.md
├── project-structure.md
├── docs/
│   └── 연애법정_가상판례집_모음_정리.md
├── backend/
│   ├── README.md
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── api/
│       │   ├── __init__.py
│       │   ├── routes/
│       │   │   ├── __init__.py
│       │   │   └── chat.py
│       │   └── schemas/
│       │       ├── __init__.py
│       │       └── chat.py
│       ├── config/
│       │   ├── __init__.py
│       │   └── settings.py
│       ├── document_processing/
│       │   ├── __init__.py
│       │   ├── loader.py
│       │   ├── chunking.py
│       │   └── embedding.py
│       ├── prompts/
│       │   ├── __init__.py
│       │   └── rag_prompt.md
│       ├── rag/
│       │   ├── __init__.py
│       │   ├── retriever.py
│       │   ├── context.py
│       │   ├── llm.py
│       │   └── workflow.py
│       └── vector_db/
│           ├── __init__.py
│           └── chroma_store.py
└── frontend/
    ├── index.html
    ├── app.js
    └── styles.css
```

## 4. 데이터와 API 계약

| 호출자 → 수신자 | 입력 필드·타입 | 출력 필드·타입 | 실패 코드·응답 | 계약 문서 |
| --- | --- | --- | --- | --- |
| Frontend → Chat API | `question: string`, `messages: ChatMessage[]` | `status: string`, `answer: string`, `sources: SourceRef[]`, `message: string` | `422`, `502`, `503` | `function-breakdown.md` F-02 |
| Admin UI → Admin API | 없음 | `status`, `document_name`, `chunk_count`, `message` | `502`, `500` | `function-breakdown.md` F-12 |
| Chat API → Embedding | `text: string` | `embedding: EmbeddingVector` | Embedding 연동 오류 | `function-breakdown.md` F-05 |
| Chat API/RAG → ChromaDB | `embedding`, `chunk`, `metadata` | `RetrievedChunk[]` 또는 저장 상태 | ChromaDB 저장·검색 오류 | `function-breakdown.md` F-06 |
| Retriever → Context | `question: string`, `RetrievedChunk[]` | `Context` 또는 근거 부족 상태 | `NO_EVIDENCE`, `NO_CONTEXT` | `function-breakdown.md` F-07~F-08 |
| Context → LLM | `question`, `context`, `instructions` | `AnswerDraft` | LLM 연동 오류 또는 빈 응답 | `function-breakdown.md` F-09 |
| RAG 결과 → Frontend | `answer`, `sources`, `status`, `message` | 화면 표시 | 화면 표시 실패 | `function-breakdown.md` F-10~F-11 |

데이터 타입은 현재 구조에서의 개념적 계약이며, 실제 Pydantic 모델과 세부 필드는 구현 단계에서 확정한다.

## 5. 상태와 오류 흐름

### 문서 처리 상태

```text
대기 → 관리자 적재 요청 → 로드 → 120토큰 Chunking → Embedding → 메모리 ChromaDB 저장 → 준비 완료
                         └─ 실패 → 지식베이스 미준비
```

- 지정 문서를 읽을 수 없거나 Chunk가 생성되지 않으면 사용자 질문 처리를 시작하지 않는다.
- OpenAI Embedding 또는 ChromaDB 저장 실패 시 지식베이스 준비 실패로 기록한다.

### 질문 처리 상태

```text
대기 → 질문 검증 → LangGraph 상태 구성 → 질문 Embedding → 검색 → Context 구성 → gpt-6-luna 응답 → 출처 표시 → 완료
  ├─ 빈 질문 → invalid_input
  ├─ 근거 없음 → no_evidence
  └─ 연동 실패 → service_error
```

- `no_evidence`이면 문서 밖 내용을 추측하지 않고 근거 부족 안내와 빈 출처를 반환한다.
- `service_error`이면 내부 오류 세부내용을 노출하지 않고 재시도 안내를 반환한다.
- 현재 화면 대화 이력은 요청마다 전달하지만 서버에 영구 저장하지 않는다.

## 6. 실행과 검증

### 필수 의존성

`backend/requirements.txt`에는 현재 구조에 필요한 최소 의존성만 기록한다.

- FastAPI / Uvicorn: Chat API 실행
- OpenAI: Embedding API 연동 위치
- ChromaDB: 벡터 저장·검색 위치
- python-dotenv: 환경변수 로드 위치
- Pydantic: API 계약 정의 위치

### 환경 변수 이름

값은 저장하지 않고 `.env.example`에 이름과 가짜 예시만 기록한다.

- `OPENAI_API_KEY`
- `OPENAI_EMBEDDING_MODEL`
- `LLM_MODEL`
- `CHROMA_PERSIST_DIRECTORY`
- `RAG_DOCUMENT_PATH`
- `BACKEND_HOST`
- `BACKEND_PORT`
- `FRONTEND_API_BASE_URL`

`backend/app/config/settings.py`는 프로젝트 루트의 `.env`를 자동으로 읽고, 상대 경로인 `CHROMA_PERSIST_DIRECTORY`와 `RAG_DOCUMENT_PATH`를 프로젝트 루트 기준 경로로 변환한다. `OPENAI_API_KEY`는 실제 OpenAI 호출 시점에 확인하며 설정 파일이나 문서에 값을 기록하지 않는다.

### 실행 및 검증 상태

- 실행 명령: Backend는 `backend` 폴더에서 `uvicorn app.main:app --reload`, Frontend는 `npm.cmd run dev`
- 정상 검증: Frontend `npm.cmd run build` 성공, Backend 수동 E2E 검증 필요
- 오류 검증: T-05~T-06 계획 및 API 예외 응답 구현
- 실제 실행: Frontend 빌드 완료. Backend는 실행 환경에 Python이 없어 이 환경에서 실행 검증하지 못했다.

## 확인 필요 사항과 단계 판정

| 미정 사항 | 담당·확인 방법·시점 | 영향·진행 가능 범위 |
| --- | --- | --- |
| LLM 제공 API와 구체 모델 | OpenAI API의 `gpt-6-luna`로 확정 | `.env`의 `OPENAI_API_KEY`가 필요하다. |
| Chat UI 프레임워크 | React + Vite + TypeScript로 확정 | Frontend에서 Vite 개발 서버를 실행한다. |
| ChromaDB 저장 방식 | 메모리 저장으로 확정 | Backend 재시작 시 관리자 재적재가 필요하다. |
| 실제 실행 명령과 배포 방식 | 로컬 Backend·Frontend 실행으로 확정 | Backend는 `backend` 폴더 기준으로 실행해야 한다. |

- 판정: 구현 완료 후 실행 검증 필요
- 근거: 역할별 모듈 구조를 실제 FastAPI·React·LangGraph 구현에 연결했고, `.env.example`과 프로젝트 루트 `.env` 로딩을 유지했다.
- 실행 검증: Frontend 빌드는 완료했으며 Backend는 Python 실행 환경에서 추가 검증이 필요하다.
- 다음 권장 작업: `.env`에 실제 API Key를 입력한 뒤 Backend를 실행하고 관리자 문서 적재 및 Chat E2E를 확인한다.
