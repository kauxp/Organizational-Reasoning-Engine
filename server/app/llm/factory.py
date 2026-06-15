from functools import lru_cache

from app.config import settings


@lru_cache(maxsize=1)
def get_llm_provider():
    match settings.LLM_PROVIDER:
        case "gemini":
            from app.llm.provider import GeminiProvider
            return GeminiProvider()
        case "openai":
            from app.llm.provider import OpenAIProvider
            return OpenAIProvider()
        case "anthropic":
            from app.llm.provider import AnthropicProvider
            return AnthropicProvider()
        case _:
            raise ValueError(f"Unknown LLM provider: {settings.LLM_PROVIDER!r}")
