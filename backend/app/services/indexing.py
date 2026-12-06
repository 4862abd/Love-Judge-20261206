"""지정 문서를 읽어 메모리 ChromaDB에 적재한다."""

from datetime import datetime, timezone
from threading import Lock

from app.document_processing.chunking import CaseChunker
from app.document_processing.embedding import EmbeddingService
from app.document_processing.loader import DocumentLoader
from app.vector_db.chroma_store import ChromaStore


class IndexingService:
    def __init__(
        self,
        loader: DocumentLoader,
        chunker: CaseChunker,
        embedding: EmbeddingService,
        store: ChromaStore,
    ) -> None:
        self.loader = loader
        self.chunker = chunker
        self.embedding = embedding
        self.store = store
        self.lock = Lock()
        self.status: dict[str, object] = {
            "status": "not_indexed",
            "document_name": None,
            "chunk_count": 0,
            "message": "문서가 아직 적재되지 않았습니다.",
            "updated_at": None,
        }

    def get_status(self) -> dict[str, object]:
        return {**self.status, "chunk_count": self.store.count}

    def index(self) -> dict[str, object]:
        if not self.lock.acquire(blocking=False):
            raise RuntimeError("문서 적재가 이미 진행 중입니다.")

        try:
            self.status = {**self.status, "status": "indexing", "message": "문서를 적재하는 중입니다."}
            document = self.loader.load()
            chunks = self.chunker.split(document)
            embeddings = self.embedding.embed_documents([chunk.text for chunk in chunks])
            self.store.reset()
            self.store.upsert(chunks, embeddings)
            self.status = {
                "status": "ready",
                "document_name": document.name,
                "chunk_count": len(chunks),
                "message": "문서 적재가 완료되었습니다.",
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            return self.get_status()
        except Exception as exc:
            self.status = {
                **self.status,
                "status": "failed",
                "message": "문서 적재에 실패했습니다.",
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            raise RuntimeError("문서 적재에 실패했습니다.") from exc
        finally:
            self.lock.release()
