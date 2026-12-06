"""RAG와 관리자 API가 공유하는 메모리 런타임 객체."""

from app.config.settings import settings
from app.document_processing.chunking import CaseChunker
from app.document_processing.embedding import EmbeddingService
from app.document_processing.loader import DocumentLoader
from app.rag.llm import LLMService
from app.rag.retriever import Retriever
from app.rag.workflow import RAGWorkflow
from app.services.indexing import IndexingService
from app.vector_db.chroma_store import ChromaStore


embedding_service = EmbeddingService()
vector_store = ChromaStore()
indexing_service = IndexingService(
    loader=DocumentLoader(settings.rag_document_path),
    chunker=CaseChunker(),
    embedding=embedding_service,
    store=vector_store,
)
rag_workflow = RAGWorkflow(
    retriever=Retriever(embedding_service, vector_store),
    llm=LLMService(),
)
