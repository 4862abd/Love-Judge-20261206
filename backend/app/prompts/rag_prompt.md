# RAG Prompt

검색된 Chunk와 현재 화면의 대화 이력을 Context로 사용하고, Context 밖의 내용을 추측하지 않도록 하는 Prompt를 관리하는 파일입니다.

실제 시스템 Prompt 문안은 같은 폴더의 `rag_prompt.py`에서 관리하며, `LLMService`가 이를 사용합니다.
