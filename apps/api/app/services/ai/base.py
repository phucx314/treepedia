from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


@dataclass
class AIMessage:
    role: str  # "user" | "assistant" | "system"
    content: str


@dataclass
class AIResponse:
    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = ""
    provider: str = ""


@runtime_checkable
class AIProvider(Protocol):
    """Protocol all AI providers must satisfy."""

    async def generate(self, messages: list[AIMessage]) -> AIResponse:
        """Generate a response for the given message history."""
        ...

    async def generate_title(self, text: str) -> str:
        """Generate a short title from the given text (uses cheap/fast model)."""
        ...
