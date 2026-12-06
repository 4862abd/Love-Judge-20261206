"""질문 Embedding으로 ChromaDB의 관련 Chunk를 검색한다."""

from typing import Any

from app.document_processing.embedding import EmbeddingService
from app.vector_db.chroma_store import ChromaStore


class Retriever:
    def __init__(self, embedding_service: EmbeddingService, store: ChromaStore) -> None:
        self.embedding_service = embedding_service
        self.store = store

    def retrieve(self, question: str, limit: int = 5) -> list[dict[str, Any]]:
        query_embedding = self.embedding_service.embed_query(question)
        return self.store.query(query_embedding, limit=limit)
