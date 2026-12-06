"""tiktoken 기반 판례 Chunking."""

from dataclasses import dataclass
import re

import tiktoken

from app.config.settings import settings
from app.document_processing.loader import LoadedDocument


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    text: str
    metadata: dict[str, str]


class CaseChunker:
    def __init__(
        self,
        chunk_size_tokens: int = settings.chunk_size_tokens,
        chunk_overlap_tokens: int = settings.chunk_overlap_tokens,
    ) -> None:
        if chunk_size_tokens <= 0:
            raise ValueError("chunk_size_tokens는 1 이상이어야 합니다.")
        if chunk_overlap_tokens < 0 or chunk_overlap_tokens >= chunk_size_tokens:
            raise ValueError("chunk_overlap_tokens는 chunk_size_tokens보다 작아야 합니다.")

        self.chunk_size_tokens = chunk_size_tokens
        self.chunk_overlap_tokens = chunk_overlap_tokens
        self.encoding = tiktoken.encoding_for_model(settings.openai_embedding_model)

    def split(self, document: LoadedDocument) -> list[DocumentChunk]:
        sections = re.split(r"(?=^###\s+)", document.content, flags=re.MULTILINE)
        chunks: list[DocumentChunk] = []

        for section in (item.strip() for item in sections):
            if not section.startswith("###"):
                continue

            heading = section.splitlines()[0]
            match = re.search(r"연애법원\s+([^|]+)\s*\|\s*(.+)$", heading)
            case_id = match.group(1).strip() if match else "unknown-case"
            title = match.group(2).strip() if match else heading.lstrip("# ").strip()
            tokens = self.encoding.encode(section)
            step = self.chunk_size_tokens - self.chunk_overlap_tokens

            for index, start in enumerate(range(0, len(tokens), step)):
                chunk_tokens = tokens[start : start + self.chunk_size_tokens]
                if not chunk_tokens:
                    continue
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{case_id}-{index}",
                        text=self.encoding.decode(chunk_tokens),
                        metadata={
                            "case_id": case_id,
                            "title": title,
                            "document_name": document.name,
                        },
                    )
                )

        if not chunks:
            raise ValueError("문서에서 판례 Chunk를 만들지 못했습니다.")
        return chunks
