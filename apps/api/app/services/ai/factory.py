from app.core.config import settings
from app.services.ai.base import AIProvider


def get_ai_provider() -> AIProvider:
    """Return the correct AI provider based on settings.AI_PROVIDER."""
    provider = settings.AI_PROVIDER.lower().strip()

    if provider == "openai":
        from app.services.ai.openai_provider import OpenAIProvider

        return OpenAIProvider()  # type: ignore[return-value]

    if provider == "anthropic":
        from app.services.ai.anthropic_provider import AnthropicProvider

        return AnthropicProvider()  # type: ignore[return-value]

    if provider == "gemini":
        from app.services.ai.gemini_provider import GeminiProvider

        return GeminiProvider()  # type: ignore[return-value]

    # Default to mock (also handles explicit "mock")
    from app.services.ai.mock_provider import MockProvider

    return MockProvider()  # type: ignore[return-value]
