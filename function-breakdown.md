# 기능 분해표

## 1. 프로젝트 정보

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | 연애법정 고객대응 챗봇 |
| 기준 문서 | `requirements.md`, `docs/연애법정_가상판례집_모음_정리.md` |
| 작성일 | 2026-12-06 |
| 1차 목표 | 사용자 질문부터 관련 Chunk 검색, Context 구성, LLM 답변, 출처 표시까지의 전체 흐름을 동작 가능한 기능 단위로 정의한다. |
| 확정 기술 | React + Vite + TypeScript, Python + FastAPI, LangGraph, 메모리 ChromaDB, gpt-6-luna |

## 2. 전체 기능 흐름

### 2.1 지식베이스 준비 흐름

```text
F-03 Document Loader
  → F-04 Chunking
  → F-05 Embedding(OpenAI API)
  → F-06 VectorDB(ChromaDB)
```

지정된 `연애법정_가상판례집_모음_정리.md`만 지식 문서로 사용한다. Document Loader는 관리자 화면이나 공개 업로드 기능이 아니라, 챗봇이 질문을 받기 전에 지식베이스를 준비하는 내부 기능으로 정의한다.

### 2.2 사용자 질문 처리 흐름

```text
F-01 Chat UI
  → F-02 Chat API
  → F-05 Embedding(OpenAI API)
  → F-07 Retriever
  → F-08 RAG Prompt
  → F-09 LLM 응답
  → F-10 출처 표시
  → F-01 Chat UI
```

관련 Chunk를 찾지 못하면 F-07에서 근거 부족 상태를 반환하고, F-02가 추측 없는 무답 안내를 F-01로 전달한다. 관련 Chunk가 있더라도 Context로 답할 수 없는 질문은 F-08의 제한 조건에 따라 LLM이 근거 부족을 안내하도록 한다.

## 3. 기능 분해표

| F-ID | 대분류 | 세부 기능 | 입력 | 처리 | 출력 | 구현 우선순위 | 관련 Agent/API |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F-01 | 화면 | Chat UI | 사용자 질문 텍스트, Chat API 응답 | 질문 입력창과 전송 동작을 제공하고, 답변·출처·오류 안내를 구분해 표시한다. | 질문 입력, 답변 메시지, 출처, 안내 메시지 | 높음 | Frontend |
| F-02 | API | Chat API | `question: string` | 질문을 검증하고 Retriever부터 출처 표시까지의 처리 흐름을 호출한 뒤 일관된 응답으로 반환한다. | `answer: string`, `sources: SourceRef[]`, `status`, 안내 메시지 | 높음 | Chat API |
| F-03 | 문서 처리 | Document Loader | 지정 Markdown 파일 | 문서 파일을 읽고 원문과 파일 출처를 전달한다. 공개 파일 업로드나 여러 문서 관리는 포함하지 않는다. | `Document` | 높음 | Document Pipeline |
| F-04 | 문서 처리 | Chunking | `Document` | 판례의 사건 단위와 내용이 유지되도록 문서를 검색 가능한 Chunk로 나누고 출처 메타데이터를 붙인다. | `Chunk[]` | 높음 | Document Pipeline |
| F-05 | AI 처리 | Embedding | `Chunk` 또는 사용자 질문 | OpenAI API 기반 Embedding Model로 문서 Chunk와 질문을 같은 검색 공간의 벡터로 변환한다. | `EmbeddingVector` | 높음 | OpenAI API |
| F-06 | 데이터 | VectorDB | Chunk, Embedding, 출처 메타데이터, 질문 Embedding | ChromaDB에 문서 벡터를 저장하고 질문과 가까운 Chunk를 조회할 수 있게 한다. | 저장 완료 상태, 검색 후보 Chunk | 높음 | ChromaDB |
| F-07 | AI 처리 | Retriever | 사용자 질문 또는 질문 Embedding | ChromaDB에서 관련 판례 Chunk를 검색하고 답변에 사용할 후보와 출처를 반환한다. 관련 근거가 없으면 근거 부족 상태를 반환한다. | `RetrievedChunk[]` 또는 `NO_EVIDENCE` | 높음 | Retriever / ChromaDB |
| F-08 | AI 처리 | RAG Prompt 및 Context 구성 | 사용자 질문, `RetrievedChunk[]` | 검색된 Chunk만 Context로 구성하고, Context 밖의 내용을 추측하지 않으며 근거가 부족하면 답하지 않도록 LLM 입력 조건을 만든다. | `RAGPrompt` 또는 `NO_CONTEXT` | 높음 | RAG Workflow |
| F-09 | AI 처리 | LLM 응답 | `RAGPrompt` | Context에 근거해 사건 개요, 판결, 판단 요지를 한국어로 답하고 실제 법률 자문처럼 단정하지 않는다. | `AnswerDraft` | 높음 | LLM |
| F-10 | 화면/응답 | 출처 표시 | 답변 초안, 검색된 출처 메타데이터 | 답변의 근거가 된 사건 번호·사건명·문서명을 연결해 표시한다. LLM이 임의로 만든 출처는 사용하지 않는다. | `SourceRef[]`가 포함된 최종 응답 | 높음 | Chat API / Frontend |
| F-11 | 예외 처리 | 입력·근거 부족·연동 오류 처리 | 오류 상태, 빈 질문, 검색 결과 없음 | 사용자에게 재입력 또는 잠시 후 재시도 안내를 제공하고, 근거 없는 답변 생성을 중단한다. | 오류/무답 안내 | 높음 | Chat API / Frontend |

## 4. API 기능 목록

외부에 노출되는 MVP API는 질문 처리용 Chat API 1개로 제한한다. Document Loader, Chunking, Embedding, VectorDB는 공개 관리자 API가 아니라 지식베이스 준비 단계의 내부 기능으로 둔다.

| 기능 | Endpoint 후보 | 설명 | 우선순위 |
| --- | --- | --- | --- |
| 질문 처리 | `POST /api/chat` | 사용자 질문과 현재 화면 `messages`를 받고, LangGraph 검색·Context·LLM·출처 결과를 반환한다. | 높음 |
| 문서 적재 | `POST /api/admin/index` | 지정 문서를 재처리해 메모리 ChromaDB를 갱신한다. | 높음 |
| 인덱스 상태 | `GET /api/admin/index-status` | 문서 적재 상태와 Chunk 수를 반환한다. | 높음 |

### Chat API 논리 응답 계약

| 필드 | 타입 | 필수 | 설명 |
| --- | --- | --- | --- |
| `status` | 문자열 | 필수 | `success`, `no_evidence`, `invalid_input`, `service_error` 중 하나의 처리 상태를 나타낸다. |
| `answer` | 문자열 | 조건부 | 정상 답변 또는 근거 부족 안내 문구이다. |
| `sources` | `SourceRef[]` | 필수 | 정상 답변에서는 근거 출처 목록, 무답·오류에서는 빈 목록이다. |
| `message` | 문자열 | 조건부 | 입력 오류나 서비스 오류 시 사용자에게 보여줄 안내이다. |

## 5. AI Agent 기능 목록

| Agent 기능 | 입력 | 처리 | 출력 | 우선순위 |
| --- | --- | --- | --- | --- |
| 관련 판례 Retriever | `question: string` 또는 `question_embedding` | 질문을 검색 기준으로 사용해 ChromaDB의 관련 Chunk를 조회하고 근거 충분 여부를 판단한다. | `RetrievedChunk[]` 또는 `NO_EVIDENCE` | 높음 |
| RAG Prompt 구성 | 질문, `RetrievedChunk[]` | 검색 결과만 Context에 넣고, 문서 밖의 지식 사용 금지·근거 부족 시 고지·가상 판례 성격 유지 조건을 포함한다. | `RAGPrompt` 또는 `NO_CONTEXT` | 높음 |
| 문서 근거 답변 생성 | `RAGPrompt` | Context의 사건 개요, 판결, 판단 요지를 바탕으로 한국어 답변을 생성한다. | `AnswerDraft` | 높음 |

## 6. 후순위 기능

| 기능 | 후순위 이유 | 추후 구현 방향 |
| --- | --- | --- |
| 로그인·회원별 대화 관리 | 현재 MVP의 질문-답변 핵심 흐름에 필요하지 않다. | 개인화가 목적에 추가될 때 별도 요구사항으로 정의한다. |
| 외부 실시간 데이터 연동 | 답변 근거를 지정된 가상 판례 문서로 한정한다. | 프로젝트 목적과 데이터 범위가 변경될 때 별도 RAG 소스로 검토한다. |

위 기능들은 1차 MVP에 포함하지 않으며, 현재 문서에 없는 기능이나 데이터를 구현하지 않는다.

## 7. 추천 구현 순서

| 순서 | 기능 | 이유 |
| --- | --- | --- |
| 1 | F-03 Document Loader | 지정 문서를 읽을 수 있어야 이후 모든 RAG 단계가 시작된다. |
| 2 | F-04 Chunking | 판례 단위와 출처를 유지한 검색 단위를 만든다. |
| 3 | F-05 Embedding | 문서 Chunk와 사용자 질문을 의미 검색 가능한 벡터로 변환한다. |
| 4 | F-06 VectorDB | ChromaDB에 문서 벡터를 저장하고 조회 기반을 만든다. |
| 5 | F-07 Retriever | 사용자 질문에 맞는 관련 판례 Chunk를 검색한다. |
| 6 | F-08 RAG Prompt | 검색 Chunk를 Context로 묶고 답변 제한 조건을 적용한다. |
| 7 | F-09 LLM 응답 | Context 기반 한국어 답변을 생성한다. |
| 8 | F-10 출처 표시 | 답변에 사건 번호·사건명·문서 출처를 연결한다. |
| 9 | F-02 Chat API | 전체 RAG 흐름을 질문 요청과 응답 계약으로 연결한다. |
| 10 | F-01 Chat UI | 사용자가 질문하고 답변·출처·오류를 확인할 수 있게 한다. |
| 11 | F-11 예외 처리 | 빈 질문, 근거 없음, 연동 실패를 사용자에게 안전하게 안내한다. |

## 요구사항 추적

| F-ID | 연결 R-ID | 기능과 우선순위 | 정상·오류 검증 T-ID |
| --- | --- | --- | --- |
| F-01 | R-02, R-03, R-04, R-05 | 질문 입력과 답변·출처·무답을 보여주는 화면 / 높음 | T-02, T-03, T-04, T-05 |
| F-02 | R-02, R-03, R-04, R-05, R-06 | 전체 질문 처리 API / 높음 | T-02, T-03, T-04, T-05, T-06 |
| F-03 | R-01 | 지정 문서 로딩 / 높음 | T-01 |
| F-04 | R-01 | 판례 Chunk 생성 / 높음 | T-01 |
| F-05 | R-01, R-02 | 문서·질문 Embedding / 높음 | T-01, T-02 |
| F-06 | R-01, R-02 | ChromaDB 저장·조회 / 높음 | T-01, T-02 |
| F-07 | R-02, R-03, R-05 | 관련 Chunk 검색·근거 부족 판정 / 높음 | T-02, T-03, T-05 |
| F-08 | R-03, R-05, R-06 | 검색 Context와 답변 제한 조건 구성 / 높음 | T-03, T-05, T-06 |
| F-09 | R-03, R-05, R-06 | 문서 근거 한국어 답변 / 높음 | T-03, T-05, T-06 |
| F-10 | R-04 | 답변에 출처 연결 / 높음 | T-04 |
| F-11 | R-02, R-05, R-06 | 오류·무답·가상 판례 고지 / 높음 | T-02, T-05, T-06 |

## 기능별 상세 계약

### F-01 Chat UI

- 선행 기능: F-02 Chat API의 요청·응답 계약 정의
- 후행 기능: 사용자의 질문을 F-02로 전달하고, 응답을 받은 뒤 F-10의 출처와 F-11의 안내를 표시한다.
- 입력 필드: `question: string`, 필수; 화면 상태로 `messages: ChatMessage[]`를 유지한다.
- 처리: 질문 입력, 전송, 처리 중 상태, 답변 텍스트, 출처 목록, 무답·오류 안내를 구분해 표시한다. 다음 질문 전송 시 이전 화면 대화를 함께 보낸다.
- 출력 필드: `question: string`, `answer: string`, `sources: SourceRef[]`, `status: string`.
- 실패 조건: 빈 질문, Chat API 연결 실패, API가 반환한 `service_error`.
- 사용자 안내: “질문을 입력해 주세요”, “답변을 가져오지 못했습니다. 잠시 후 다시 시도해 주세요” 등 상태에 맞는 안내를 보여준다.
- 후속 단계: 유효 질문은 F-02로 진행하고, 빈 질문은 API 호출 없이 중단한다. 응답을 받으면 종료한다.
- 검증 입력·기대값: `연락 없이 약속에 세 시간 늦은 경우 누가 더 책임이 큰가?` 입력 시 답변과 출처가 화면에 표시된다.

### F-02 Chat API

- 선행 기능: F-01의 요청, F-05~F-10의 처리 계약
- 후행 기능: F-01에 최종 `ChatResponse`를 반환한다.
- 입력 필드: `question: string`, 필수; `messages: ChatMessage[]`, 선택.
- 처리: 입력 검증 → 현재 질문 Embedding → LangGraph Retriever → Context 구성(대화 이력 포함) → gpt-6-luna 응답 → F-10 출처 표시 결과 조합.
- 출력 필드: `status: string`, `answer: string`, `sources: SourceRef[]`, `message: string`.
- 실패 조건: 빈 질문, 지식베이스 미준비, OpenAI API 실패, ChromaDB 조회 실패, LLM 실패.
- 사용자 안내: 오류 종류를 내부 오류로 노출하지 않고 재입력 또는 재시도 안내를 반환한다.
- 후속 단계: 정상 요청은 RAG 흐름을 진행한다. `NO_EVIDENCE` 또는 치명적 오류는 LLM 호출을 중단하고 안내 응답으로 종료한다.
- 검증 입력·기대값: 정상 질문은 `success`와 답변·출처를 반환하고, 빈 문자열은 `invalid_input`을 반환한다.

### F-03 Document Loader

- 선행 기능: 지정 문서 위치와 읽기 권한 확인
- 후행 기능: F-04 Chunking에 `Document`를 전달한다.
- 입력 필드: `document_path: string`, 필수; 지정된 Markdown 파일 경로만 허용한다.
- 처리: 파일을 읽고 원문과 문서명을 보존한다.
- 출력 필드: `document_name: string`, `content: string`, `source_type: string`.
- 실패 조건: 파일 없음, 읽기 실패, 빈 문서, 지정 문서가 아닌 파일 사용.
- 사용자 안내: 지식베이스 준비 실패 상태를 기록하고 질문 처리 전 재준비가 필요함을 안내한다.
- 후속 단계: 읽기에 성공하면 F-04로 진행한다. 실패하면 문서 처리 흐름을 중단한다.
- 검증 입력·기대값: 지정 파일 로드 시 150개 가상 판례의 원문이 다음 단계로 전달된다.

### F-04 Chunking

- 선행 기능: F-03 Document Loader
- 후행 기능: F-05 Embedding에 `Chunk[]`를 전달한다.
- 입력 필드: `Document.content: string`, `Document.document_name: string`, 필수.
- 처리: tiktoken으로 선택 Embedding 모델 기준 토큰을 계산해 120토큰 단위, overlap 0으로 사건의 제목·사건 개요·판결·판단 요지를 나눈다.
- 출력 필드: `chunk_id: string`, `text: string`, `source_case_id: string`, `source_title: string`, `document_name: string`.
- 실패 조건: Chunk가 0개이거나 출처 메타데이터를 연결할 수 없음.
- 사용자 안내: 지식베이스 준비 실패로 처리하고 사용자가 질문을 보내기 전에 복구하도록 한다.
- 후속 단계: 유효한 Chunk가 있으면 F-05로 진행한다. 하나도 없으면 중단한다.
- 검증 입력·기대값: `연애법원 2026-식탐-01`의 사건 개요·판결·판단 요지가 검색 가능한 Chunk와 동일한 출처로 묶인다.

### F-05 Embedding

- 선행 기능: 문서 처리에서는 F-04, 질문 처리에서는 F-02
- 후행 기능: 문서 Chunk는 F-06, 질문 벡터는 F-07로 전달한다.
- 입력 필드: `text: string`, 필수; 문서 Chunk 또는 사용자 질문이다.
- 처리: OpenAI API 기반 Embedding Model에 텍스트를 전달해 벡터를 생성한다.
- 출력 필드: `embedding: EmbeddingVector`, `source_ref: string`, 필수.
- 실패 조건: API 인증·네트워크·사용량 제한·응답 형식 오류, 빈 텍스트.
- 사용자 안내: 문서 처리 실패는 지식베이스 준비 실패로, 질문 처리 실패는 일시적 처리 오류로 안내한다.
- 후속 단계: 문서 벡터는 F-06으로, 질문 벡터는 F-07로 진행한다. 생성 실패 시 해당 흐름을 중단한다.
- 검증 입력·기대값: 같은 판례와 관련된 질문이 검색 가능한 벡터로 변환되고, 빈 텍스트는 처리되지 않는다.

### F-06 VectorDB

- 선행 기능: F-05의 문서 Chunk Embedding
- 후행 기능: 저장 완료 후 F-07이 질문 벡터로 검색한다.
- 입력 필드: 저장 시 `chunk_id`, `text`, `embedding`, `source_case_id`, `source_title`, `document_name`; 검색 시 `question_embedding`.
- 처리: 메모리 기반 ChromaDB에 Chunk와 출처 메타데이터를 저장하고 질문 벡터와 관련된 후보를 조회한다. 프로세스가 재시작되면 인덱스는 초기화된다.
- 출력 필드: 저장 시 `index_status: string`; 검색 시 `RetrievedChunk[]`.
- 실패 조건: ChromaDB 연결·저장·조회 실패, 저장 데이터와 메타데이터 불일치.
- 사용자 안내: 검색 불가 상태를 서비스 오류로 안내하며 근거 없는 답변은 생성하지 않는다.
- 후속 단계: 저장 성공 후 질문 검색을 허용한다. 조회 실패는 F-02에 오류를 반환한다.
- 검증 입력·기대값: `2026-식탐-01` 관련 질문에 해당 사건 Chunk와 출처 메타데이터가 검색 결과로 반환된다.

### F-07 Retriever

- 선행 기능: F-05 질문 Embedding, F-06 ChromaDB
- 후행 기능: 관련 결과는 F-08, 결과 없음은 F-02의 무답 처리로 전달한다.
- 입력 필드: `question: string`, `question_embedding: EmbeddingVector`, 필수.
- 처리: ChromaDB에서 의미적으로 관련된 Chunk를 조회하고, 질문에 답할 근거로 사용할 수 있는지 판정한다. 검색 개수와 구체적인 관련성 임계값은 후속 설계에서 정한다.
- 출력 필드: `retrieved_chunks: RetrievedChunk[]`, `evidence_status: string` (`available` 또는 `no_evidence`).
- 실패 조건: 검색 결과 없음, 관련성이 낮은 결과만 존재, VectorDB 조회 실패.
- 사용자 안내: `no_evidence`이면 “등록된 판례 문서에서 확인되는 근거가 없습니다”라고 안내한다.
- 후속 단계: `available`이면 F-08로 진행한다. `no_evidence`이면 LLM 호출을 중단하고 F-02로 돌아간다.
- 검증 입력·기대값: 문서에 있는 사건 질문은 관련 Chunk를 반환하고, 연애법정 운영시간처럼 문서에 없는 질문은 `no_evidence`를 반환한다.

### F-08 RAG Prompt 및 Context 구성

- 선행 기능: F-02 질문 검증, F-07 관련 Chunk 검색
- 후행 기능: 유효한 Prompt는 F-09 LLM 응답으로 전달한다.
- 입력 필드: `question: string`, `messages: ChatMessage[]`, `retrieved_chunks: RetrievedChunk[]`, 필수.
- 처리: 질문·현재 화면 대화·검색 Chunk를 LangGraph 상태에서 Context로 구성하고, Context에 없는 사실을 만들지 않으며, 답할 근거가 없으면 근거 부족을 알리도록 조건을 포함한다.
- 출력 필드: `question: string`, `context: string`, `instructions: string`, `source_refs: SourceRef[]`.
- 실패 조건: Context가 비어 있음, 출처가 없는 Chunk, 질문과 검색 결과의 연결 불명확.
- 사용자 안내: Prompt를 사용자에게 직접 노출하지 않고, 근거 부족 안내만 최종 응답으로 전달한다.
- 후속 단계: 유효한 Context는 F-09로 진행한다. `NO_CONTEXT`이면 F-02가 무답 응답을 반환한다.
- 검증 입력·기대값: 검색된 `2026-식탐-01` Chunk가 Context에 포함되고, 문서 밖의 일반 법률 지식을 답하라는 조건은 포함되지 않는다.

### F-09 LLM 응답

- 선행 기능: F-08 RAG Prompt
- 후행 기능: 답변 초안을 F-10으로 전달한다.
- 입력 필드: `question: string`, `context: string`, `instructions: string`, 필수.
- 처리: gpt-6-luna가 Context와 현재 화면 대화 이력에 근거해 사건의 관련성, 판결, 판단 요지를 한국어로 설명한다. 문서에 없는 내용은 모른다고 답하고 실제 법률 자문처럼 단정하지 않는다.
- 출력 필드: `answer_text: string`, `used_source_refs: SourceRef[]` 또는 `grounding_status: string`.
- 실패 조건: LLM API 오류, 빈 응답, Context와 무관한 답변, 출처 없는 단정.
- 사용자 안내: 일시적 생성 실패를 안내하고 재시도를 요청한다. 생성된 답변이 근거를 벗어나면 결과를 정상 답변으로 표시하지 않는다.
- 후속 단계: 유효한 초안은 F-10으로 진행한다. 실패하면 F-02에 오류를 반환한다.
- 검증 입력·기대값: `2026-식탐-01`의 “A 책임 인정(80:20)”과 판단 요지가 문서 내용과 충돌 없이 요약된다.

### F-10 출처 표시

- 선행 기능: F-07의 검색 출처, F-09의 답변 초안
- 후행 기능: 최종 응답을 F-02가 F-01로 반환한다.
- 입력 필드: `answer_text: string`, `source_refs: SourceRef[]`, 필수.
- 처리: 검색 결과의 사건 번호·사건명·문서명을 사용해 답변에 출처를 붙인다. LLM이 새로 만든 출처명은 검증되지 않은 것으로 취급한다.
- 출력 필드: `answer: string`, `sources: SourceRef[]`, `status: success`.
- 실패 조건: 답변과 출처 연결 불가, 출처 메타데이터 누락, 근거 없는 답변.
- 사용자 안내: 출처를 확인할 수 없으면 답변을 확정적 판례 안내로 표시하지 않는다.
- 후속 단계: 출처가 검증되면 F-01에 최종 표시한다. 검증되지 않으면 F-02에 오류 또는 근거 부족 상태를 반환한다.
- 검증 입력·기대값: 답변 아래에 해당 사건의 번호·제목과 지정 문서명이 표시된다.

### F-11 입력·근거 부족·연동 오류 처리

- 선행 기능: F-01~F-10의 각 오류 상태
- 후행 기능: 복구 가능한 입력 오류는 F-01 재입력으로, 처리 불가능한 오류는 현재 요청 종료로 이어진다.
- 입력 필드: `error_type: string`, `status: string`, 사용자 질문.
- 처리: 빈 질문, 지식베이스 미준비, 검색 결과 없음, 외부 API 실패, LLM 실패를 구분해 최소 안내를 반환한다.
- 출력 필드: `status: string`, `message: string`, `sources: []`.
- 실패 조건: 내부 오류가 사용자에게 노출되거나, 오류 상태에서 근거 없는 답변이 출력됨.
- 사용자 안내: 재입력·질문 구체화·잠시 후 재시도 중 적합한 안내를 제공한다.
- 후속 단계: 빈 질문은 새 질문 입력으로, `no_evidence`는 문서 관련 질문 재입력으로 유도한다. 복구 불가능한 연동 오류는 요청을 종료한다.
- 검증 입력·기대값: 빈 질문은 `invalid_input`, 문서에 없는 질문은 `no_evidence`, 연동 실패는 `service_error`로 구분된다.

## 확인 필요 사항과 단계 판정

| 미정 사항 | 담당·확인 방법·시점 | 영향·진행 가능 범위 |
| --- | --- | --- |
| LLM 제공 API와 구체 모델 | 확정된 구현 환경 | OpenAI API의 `gpt-6-luna`를 사용한다. |
| ChromaDB 저장 방식 | 확정된 구현 환경 | 메모리 기반 ChromaDB를 사용하며 프로세스 재시작 시 인덱스가 초기화된다. |
| Chunk 크기·겹침 | 확정된 구현 환경 | tiktoken으로 Embedding 모델 기준 120토큰, overlap 0을 사용한다. |
| Chat UI 실행 형태 | 확정된 구현 환경 | React + Vite + TypeScript로 구성한다. |

- 판정: 구현 기준 확정
- 근거: 요청한 핵심 기능과 입력·처리·출력·연결 관계, 실패 흐름, 요구사항 추적을 정의했으며 OpenAI API·gpt-6-luna·메모리 ChromaDB·React + Vite + TypeScript·120토큰 Chunking 조건이 확정되었다.
- 실행 검증: 해당 없음(기능 분해 계획 단계이며 코드 구현과 실행 테스트를 수행하지 않음)
- 다음 권장 작업: `mvp-plan.md`의 완료 기준에 따라 백엔드 환경에서 실제 API 호출과 수동 E2E 검증을 수행한다.
