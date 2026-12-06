"""지정 Markdown 지식 문서를 읽는다."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LoadedDocument:
    name: str
    path: str
    content: str


class DocumentLoader:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> LoadedDocument:
        if not self.path.exists():
            raise FileNotFoundError(f"RAG 문서를 찾을 수 없습니다: {self.path}")

        content = self.path.read_text(encoding="utf-8").strip()
        if not content:
            raise ValueError("RAG 문서가 비어 있습니다.")

        return LoadedDocument(
            name=self.path.name,
            path=str(self.path),
            content=content,
        )
