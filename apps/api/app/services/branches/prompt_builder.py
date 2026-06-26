"""
prompt_builder.py

CRITICAL CONTEXT ISOLATION RULE (from AGENT.md / PROJECT_CONTEXT.md):
When generating a branch answer, only include:
  1. Original root question
  2. Exact selected text
  3. Excerpt from the PARENT answer (PARENT_EXCERPT_TOKENS tokens around selected_start_offset)
  4. Branch-local messages

NEVER include:
  - Sibling branch messages
  - Full session history
  - Other node messages
"""

from app.core.config import settings
from app.models.message import Message
from app.services.ai.base import AIMessage

# Approximate chars per token (rough estimate for excerpt slicing)
CHARS_PER_TOKEN = 4


def build_root_prompt(question: str) -> list[AIMessage]:
    """Build the prompt for the root question — only system instruction + user question."""
    return [
        AIMessage(
            role="system",
            content=(
                "You are an expert AI learning assistant inside Treepedia. "
                "Your goal is to explain complex concepts in an incredibly engaging, intuitive, and insightful way. "
                "Use formatting (bolding, lists) to make the text scannable. "
                "Break down concepts logically, use analogies if helpful, and avoid sounding like a generic robot. "
                "Speak naturally, directly, and confidently to the user."
            ),
        ),
        AIMessage(role="user", content=question),
    ]


def _extract_excerpt(
    parent_content: str,
    selected_start_offset: int | None,
    excerpt_chars: int,
) -> str:
    """
    Extract a bounded excerpt from the parent answer around the selected offset.
    Falls back to the start of the content if no offset is given.
    """
    if not parent_content:
        return ""

    center = selected_start_offset if selected_start_offset is not None else 0
    half = excerpt_chars // 2
    start = max(0, center - half)
    end = min(len(parent_content), center + half)

    excerpt = parent_content[start:end].strip()

    # Add ellipsis markers if we clipped
    if start > 0:
        excerpt = "…" + excerpt
    if end < len(parent_content):
        excerpt = excerpt + "…"

    return excerpt


def build_branch_prompt(
    *,
    root_question: str,
    selected_text: str,
    selected_start_offset: int | None,
    parent_answer_content: str,
    branch_question: str,
    branch_messages: list[Message],  # ONLY messages from this branch node
) -> list[AIMessage]:
    """
    Build the prompt for a branch question.

    Includes ONLY:
    - system instruction
    - original root question
    - exact selected text from parent answer
    - bounded excerpt from parent answer around the selection
    - branch-local message history
    - the new branch question

    Does NOT include any sibling branch messages, unrelated threads, or full
    session history.
    """
    excerpt_chars = settings.PARENT_EXCERPT_TOKENS * CHARS_PER_TOKEN
    excerpt = _extract_excerpt(parent_answer_content, selected_start_offset, excerpt_chars)

    messages: list[AIMessage] = [
        AIMessage(
            role="system",
            content=(
                "You are an expert AI learning assistant inside Treepedia. "
                "The user highlighted a specific term or concept from a previous answer to dive deeper. "
                "Your goal is to explain the highlighted concept in an engaging, insightful, and intuitive way, using the provided context as a baseline. "
                "Use formatting (bolding, lists) to make the text scannable, use analogies if helpful, and avoid sounding like a generic robot. "
                "Speak naturally and confidently."
            ),
        ),
        AIMessage(
            role="user",
            content=(
                f"## Original question\n{root_question}\n\n"
                f"## Term you highlighted\n{selected_text}\n\n"
                f"## Context from the answer (excerpt)\n{excerpt}"
            ),
        ),
        AIMessage(
            role="assistant",
            content=(
                "I understand. I'll focus my explanation on "
                f'"{selected_text}" and its context.'
            ),
        ),
    ]

    # Append ONLY the branch-local message history (NOT sibling branches)
    for msg in branch_messages:
        messages.append(AIMessage(role=msg.role, content=msg.content))

    # Finally append the new question
    messages.append(AIMessage(role="user", content=branch_question))

    return messages


def build_follow_up_prompt(
    *,
    node_messages: list[Message],  # ONLY this node's messages
    new_content: str,
) -> list[AIMessage]:
    """
    Build a follow-up prompt inside an existing node thread.
    Only includes messages from THIS node — no sibling or parent branch messages.
    """
    messages: list[AIMessage] = [
        AIMessage(
            role="system",
            content=(
                "You are an expert AI learning assistant inside Treepedia. "
                "Continue the conversation using the context already established. "
                "Keep your answers highly engaging, well-formatted, and avoid sounding like a generic robot. "
                "If the user uses short chat abbreviations (like 'rep?', 'alo'), understand it as conversational meta-chat and reply naturally without over-explaining the word itself."
            ),
        ),
    ]
    for msg in node_messages:
        messages.append(AIMessage(role=msg.role, content=msg.content))
    messages.append(AIMessage(role="user", content=new_content))
    return messages
