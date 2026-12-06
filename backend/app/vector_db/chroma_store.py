"""메모리 기반 ChromaDB 저장·검색 어댑터."""

from typing import Any

import chromadb

from app.document_processing.chunking import DocumentChunk


class ChromaStore:
    def __init__(self, collection_name: str = "love-court-cases") -> None:
        self.client = chromadb.Client()
        self.collection = self.client.get_or_create_collection(collection_name)

    @property
    def count(self) -> int:
        return self.collection.count()

    def reset(self) -> None:
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(self.collection.name)

    def upsert(self, chunks: list[DocumentChunk], embeddings: list[list[float]]) -> None:
        self.collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=[chunk.text for chunk in chunks],
            embeddings=embeddings,
            metadatas=[chunk.metadata for chunk in chunks],
        )

    def query(self, embedding: list[float], limit: int = 5) -> list[dict[str, Any]]:
        if self.count == 0:
            return []

        result = self.collection.query(
            query_embeddings=[embedding],
            n_results=min(limit, self.count),
        )
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        return [
            {
                "text": document,
                "metadata": metadata or {},
                "distance": distance,
            }
            for document, metadata, distance in zip(documents, metadatas, distances)
        ]
