from app.services.ai.base import AIMessage, AIResponse


class MockProvider:
    """Deterministic mock provider for development and tests."""

    provider_name: str = "mock"

    async def generate(self, messages: list[AIMessage]) -> AIResponse:
        # Find the last user message to echo in the fake response
        last_user = next(
            (m.content for m in reversed(messages) if m.role == "user"),
            "unknown question",
        )
        content = f"Mock answer for: {last_user}"
        return AIResponse(
            content=content,
            prompt_tokens=len(" ".join(m.content for m in messages)) // 4,
            completion_tokens=len(content) // 4,
            model="mock-model",
            provider=self.provider_name,
        )

    async def generate_title(self, text: str) -> str:
        words = text.strip().split()[:6]
        return " ".join(words) or "Untitled Branch"
