import google.generativeai as genai

from app.core.config import settings
from app.services.ai.base import AIMessage, AIResponse


class GeminiProvider:
    """Google Gemini provider — strong model for answers, fast for titles."""

    provider_name: str = "gemini"

    def __init__(self) -> None:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self._strong_model = genai.GenerativeModel(settings.GEMINI_MODEL_STRONG)
        self._fast_model = genai.GenerativeModel(settings.GEMINI_MODEL_FAST)

    def _to_gemini_history(
        self, messages: list[AIMessage]
    ) -> tuple[str | None, list[dict]]:
        """Convert AIMessage list to Gemini history format.

        Returns (system_instruction, history_for_send_message).
        The last user message is sent via send_message; prior messages form history.
        """
        system_instruction: str | None = None
        history: list[dict] = []
        non_system = [m for m in messages if m.role != "system"]
        system_msgs = [m for m in messages if m.role == "system"]
        if system_msgs:
            system_instruction = "\n\n".join(m.content for m in system_msgs)

        # All but the last message go into history
        for msg in non_system[:-1]:
            gemini_role = "model" if msg.role == "assistant" else "user"
            history.append({"role": gemini_role, "parts": [msg.content]})

        return system_instruction, history

    async def generate(self, messages: list[AIMessage]) -> AIResponse:
        system_instruction, history = self._to_gemini_history(messages)
        non_system = [m for m in messages if m.role != "system"]

        if not non_system:
            return AIResponse(
                content="",
                model=settings.GEMINI_MODEL_STRONG,
                provider=self.provider_name,
            )

        last_message = non_system[-1].content

        model = (
            genai.GenerativeModel(
                settings.GEMINI_MODEL_STRONG,
                system_instruction=system_instruction,
            )
            if system_instruction
            else self._strong_model
        )

        chat = model.start_chat(history=history)
        response = await chat.send_message_async(
            last_message,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=settings.MAX_OUTPUT_TOKENS
            ),
        )
        content = response.text or ""
        usage = response.usage_metadata
        return AIResponse(
            content=content,
            prompt_tokens=getattr(usage, "prompt_token_count", 0) or 0,
            completion_tokens=getattr(usage, "candidates_token_count", 0) or 0,
            model=settings.GEMINI_MODEL_STRONG,
            provider=self.provider_name,
        )

    async def generate_title(self, text: str) -> str:
        prompt = (
            f"Generate a concise 3-6 word title for: {text[:500]}\n"
            "Return only the title, no quotes or punctuation."
        )
        response = await self._fast_model.generate_content_async(
            prompt,
            generation_config=genai.types.GenerationConfig(max_output_tokens=20),
        )
        return (response.text or "Untitled").strip()
