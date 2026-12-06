"""LangGraph 기반 Retriever → Context → LLM RAG workflow."""

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.rag.context import build_context
from app.rag.llm import LLMService, extract_responsibility
from app.rag.retriever import Retriever


class RAGState(TypedDict, total=False):
    question: str
    history: list[dict[str, str]]
    retrieved: list[dict[str, Any]]
    context: str
    sources: list[dict[str, str]]
    answer: str
    responsibility: dict[str, int]
    status: str
    message: str


class RAGWorkflow:
    def __init__(self, retriever: Retriever, llm: LLMService) -> None:
        self.retriever = retriever
        self.llm = llm
        graph = StateGraph(RAGState)
        graph.add_node("retrieve", self.retrieve_node)
        graph.add_node("build_context", self.context_node)
        graph.add_node("generate", self.generate_node)
        graph.add_edge(START, "retrieve")
        graph.add_conditional_edges(
            "retrieve",
            self.route_after_retrieve,
            {"build_context": "build_context", "no_evidence": END},
        )
        graph.add_edge("build_context", "generate")
        graph.add_edge("generate", END)
        self.graph = graph.compile()

    def retrieve_node(self, state: RAGState) -> RAGState:
        retrieved = self.retriever.retrieve(state["question"])
        if not retrieved:
            return {
                "retrieved": [],
                "sources": [],
                "status": "no_evidence",
                "message": "등록된 연애법정 사례에서 확인되는 근거가 없습니다.",
            }
        return {"retrieved": retrieved, "status": "retrieved"}

    @staticmethod
    def route_after_retrieve(state: RAGState) -> str:
        return "build_context" if state.get("retrieved") else "no_evidence"

    def context_node(self, state: RAGState) -> RAGState:
        context, sources = build_context(
            question=state["question"],
            history=state.get("history", []),
            retrieved=state["retrieved"],
        )
        return {"context": context, "sources": sources, "status": "context_ready"}

    def generate_node(self, state: RAGState) -> RAGState:
        answer = self.llm.generate(
            question=state["question"],
            context=state["context"],
            history=state.get("history", []),
        )
        responsibility = extract_responsibility(answer)
        return {
            "answer": answer,
            "responsibility": responsibility or {},
            "status": "success",
        }

    def invoke(self, question: str, history: list[dict[str, str]]) -> RAGState:
        return self.graph.invoke(
            {"question": question, "history": history, "status": "started"}
        )
