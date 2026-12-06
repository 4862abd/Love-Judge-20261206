# Backend

FastAPI Chat/Admin API와 LangGraph RAG 처리 모듈을 두는 영역입니다.

관리자 API로 지정 문서를 120토큰 Chunking·Embedding·메모리 ChromaDB 적재한 뒤 Chat API를 사용할 수 있습니다.

```powershell
cd backend
..\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- `GET /api/health`
- `POST /api/admin/index`
- `GET /api/admin/index-status`
- `POST /api/chat`
