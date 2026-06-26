from openai import AsyncOpenAI

from app.core.config import settings
from app.services.ai.base import AIMessage, AIResponse


class OpenAIProvider:
    """OpenAI provider — uses strong model for answers, fast model for titles."""

    provider_name: str = "openai"

    def __init__(self) -> None:
        self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def generate(self, messages: list[AIMessage]) -> AIResponse:
        openai_messages = [{"role": m.role, "content": m.content} for m in messages]
        response = await self._client.chat.completions.create(
            model=settings.OPENAI_MODEL_STRONG,
            messages=openai_messages,  # type: ignore[arg-type]
            max_tokens=settings.MAX_OUTPUT_TOKENS,
        )
        choice = response.choices[0]
        usage = response.usage
        return AIResponse(
            content=choice.message.content or "",
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            model=settings.OPENAI_MODEL_STRONG,
            provider=self.provider_name,
        )

    async def generate_title(self, text: str) -> str:
        response = await self._client.chat.completions.create(
            model=settings.OPENAI_MODEL_FAST,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Generate a concise 3-6 word title for the following text. "
                        "Return only the title, no quotes or punctuation."
                    ),
                },
                {"role": "user", "content": text[:500]},
            ],
            max_tokens=20,
        )
        return (response.choices[0].message.content or "Untitled").strip()
