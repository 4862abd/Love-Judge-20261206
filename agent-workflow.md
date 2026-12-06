# AI Agent Workflow 설계서

## 1. Workflow 개요

| 항목 | 내용 |
| --- | --- |
| Workflow 이름 | Love Court RAG Workflow |
| 한 줄 설명 | 현재 질문과 화면 대화를 유지하며 판례를 검색하고 근거 답변을 생성한다. |
| 해결하려는 작업 | 지정 Markdown 판례집에서 관련 Chunk를 찾아 답변과 출처를 반환한다. |
| 사용 기술 | LangGraph, OpenAI API, 메모리 ChromaDB |

## 2. Agent 목록

| Agent | 역할 | 입력 | 처리 | 출력 |
| --- | --- | --- | --- | --- |
| Retriever Node | 관련 판례 검색 | 현재 질문 | OpenAI Embedding 후 ChromaDB 검색 | `retrieved`, `status` |
| Context Node | 근거 Context 구성 | 질문, `messages`, 검색 Chunk | 검색 Chunk·출처·현재 화면 대화를 하나의 Context로 구성 | `context`, `sources` |
| Generator Node | 답변 생성 | Context, `messages`, 질문 | gpt-6-luna로 문서 근거 답변 생성 | `answer`, `status` |

## 3. Workflow 흐름

| 순서 | 단계 | 설명 | 다음 단계 |
| --- | --- | --- | --- |
| 1 | Retrieve | 현재 질문을 Embedding해 관련 Chunk를 찾는다. | 근거 있으면 Context, 없으면 End |
| 2 | Context | 검색 결과와 현재 화면 대화 이력을 Context로 만든다. | Generate |
| 3 | Generate | Context와 Prompt 조건으로 답변을 생성한다. | End |

## 4. 조건 분기

| 조건 | 이동할 단계 | 설명 |
| --- | --- | --- |
| 검색 결과가 있음 | Context | 답변 생성에 필요한 근거가 있다. |
| 검색 결과가 없음 | End | LLM을 호출하지 않고 근거 부족 안내를 반환한다. |

## 5. LangGraph 구조

| 구성 요소 | 이름 | 설명 |
| --- | --- | --- |
| State | `RAGState` | `question`, `history`, `retrieved`, `context`, `sources`, `answer`, `status`를 공유한다. |
| Node | `retrieve` | 현재 질문으로 검색한다. |
| Node | `build_context` | 검색 Chunk와 화면 대화를 묶는다. |
| Node | `generate` | gpt-6-luna를 호출한다. |
| Edge | Start → retrieve → build_context → generate → End | 정상 RAG 흐름이다. |
| Conditional Edge | retrieve → no_evidence 또는 build_context | 근거 유무에 따라 분기한다. |

## 6. 텍스트 다이어그램

```text
[Start]
  ↓
[retrieve: 현재 질문 검색]
  ├─ 근거 없음 → [무답 안내] → [End]
  └─ 근거 있음
       ↓
   [build_context: Chunk + messages]
       ↓
   [generate: gpt-6-luna]
       ↓
   [출처 포함 응답]
       ↓
     [End]
```

## 7. MVP 범위

| 구분 | 내용 |
| --- | --- |
| 포함 | 단일 지정 문서, 현재 화면 대화 이력, 관련 Chunk 검색, 근거 답변, 출처 표시, 무답 분기 |
| 제외 | 대화 영구 저장, 관리자 인증, 외부 실시간 데이터, 무제한 재시도 |

