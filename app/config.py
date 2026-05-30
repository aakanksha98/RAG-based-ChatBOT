from pathlib import Path
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _path_from_env(name: str, default: Path) -> Path:
    value = Path(os.getenv(name, str(default)))
    if value.is_absolute():
        return value
    return BASE_DIR / value


class Settings:
    openai_api_key = os.getenv("OPENAI_API_KEY", "")
    openai_chat_model = os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-mini")
    openai_embedding_model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    chroma_path = _path_from_env("CHROMA_PATH", BASE_DIR / "data" / "chroma")
    documents_path = _path_from_env("DOCUMENTS_PATH", BASE_DIR / "data" / "documents")
    chroma_collection = os.getenv("CHROMA_COLLECTION", "company_knowledge")


settings = Settings()
