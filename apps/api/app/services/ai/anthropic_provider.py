import anthropic as anthropic_sdk

from app.core.config import settings
from app.services.ai.base import AIMessage, AIResponse


class AnthropicProvider:
    """Anthropic (Claude) provider — strong model for answers, fast for titles."""

    provider_name: str = "anthropic"

    def __init__(self) -> None:
        self._client = anthropic_sdk.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def generate(self, messages: list[AIMessage]) -> AIResponse:
        # Separate system messages from the conversation
        system_parts = [m.content for m in messages if m.role == "system"]
        conv_messages = [
            {"role": m.role, "content": m.content}
            for m in messages
            if m.role != "system"
        ]
        system_prompt = "\n\n".join(system_parts) if system_parts else None

        kwargs: dict = dict(
            model=settings.ANTHROPIC_MODEL_STRONG,
            max_tokens=settings.MAX_OUTPUT_TOKENS,
            messages=conv_messages,
        )
        if system_prompt:
            kwargs["system"] = system_prompt

        response = await self._client.messages.create(**kwargs)
        content = response.content[0].text if response.content else ""
        usage = response.usage
        return AIResponse(
            content=content,
            prompt_tokens=usage.input_tokens if usage else 0,
            completion_tokens=usage.output_tokens if usage else 0,
            model=settings.ANTHROPIC_MODEL_STRONG,
            provider=self.provider_name,
        )

    async def generate_title(self, text: str) -> str:
        response = await self._client.messages.create(
            model=settings.ANTHROPIC_MODEL_FAST,
            max_tokens=20,
            system=(
                "Generate a concise 3-6 word title for the following text. "
                "Return only the title, no quotes or punctuation."
            ),
            messages=[{"role": "user", "content": text[:500]}],
        )
        return (response.content[0].text if response.content else "Untitled").strip()
