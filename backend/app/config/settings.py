"""프로젝트 루트의 .env를 읽어 애플리케이션 설정으로 제공한다."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")


def _project_path(value: str, default: str) -> Path:
    """상대 경로 환경변수를 프로젝트 루트 기준 절대 경로로 변환한다."""
    path = Path(value or default)
    return path if path.is_absolute() else PROJECT_ROOT / path


@dataclass(frozen=True)
class Settings:
    """현재 .env 양식에 대응하는 최소 애플리케이션 설정."""

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_embedding_model: str = os.getenv(
        "OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"
    )
    llm_model: str = os.getenv("LLM_MODEL", "gpt-6-luna")
    chroma_persist_directory: Path = _project_path(
        os.getenv("CHROMA_PERSIST_DIRECTORY", ""),
        "./backend/data/chroma",
    )
    rag_document_path: Path = _project_path(
        os.getenv("RAG_DOCUMENT_PATH", ""),
        "./docs/연애법정_가상판례집_모음_정리.md",
    )
    backend_host: str = os.getenv("BACKEND_HOST", "127.0.0.1")
    backend_port: int = int(os.getenv("BACKEND_PORT", "8000"))
    frontend_api_base_url: str = os.getenv(
        "FRONTEND_API_BASE_URL", "http://127.0.0.1:8000"
    )
    chunk_size_tokens: int = 120
    chunk_overlap_tokens: int = 0

    def require_openai_api_key(self) -> str:
        """OpenAI 호출 시점에만 키 존재 여부를 확인한다."""
        if not self.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY가 설정되지 않았습니다.")
        return self.openai_api_key


settings = Settings()
