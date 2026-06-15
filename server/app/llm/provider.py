import asyncio
import logging

import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted

from app.config import settings

logger = logging.getLogger(__name__)

_RETRY_DELAYS = [10, 30, 60]


class GeminiProvider:
    def __init__(self) -> None:
        genai.configure(api_key=settings.GEMINI_API_KEY)

    async def complete(self, system: str, user: str) -> str:
        model = genai.GenerativeModel(
            model_name=settings.LLM_MODEL,
            system_instruction=system,
        )
        for attempt, delay in enumerate(_RETRY_DELAYS, start=1):
            try:
                response = await model.generate_content_async(user)
                return response.text
            except ResourceExhausted:
                if attempt == len(_RETRY_DELAYS):
                    raise
                logger.warning("Gemini rate limit hit — retrying in %ds (attempt %d/%d)", delay, attempt, len(_RETRY_DELAYS))
                await asyncio.sleep(delay)


class OpenAIProvider:
    def __init__(self) -> None:
        from openai import AsyncOpenAI
        self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def complete(self, system: str, user: str) -> str:
        response = await self._client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return response.choices[0].message.content or ""


class AnthropicProvider:
    def __init__(self) -> None:
        import anthropic
        self._client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def complete(self, system: str, user: str) -> str:
        response = await self._client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=8096,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return response.content[0].text
