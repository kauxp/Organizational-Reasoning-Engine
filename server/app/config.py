from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    LLM_PROVIDER: str
    LLM_MODEL: str

    EMBED_MODEL: str
    EMBED_QUERY_PREFIX: str

    CHROMA_PERSIST_DIR: str
    DATABASE_URL: str

    TOP_K: int
    PATTERN_TOP_K: int
    RERANKER_MODEL: str
    V2_THRESHOLD: float

    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
