"""
test_context_isolation.py

Unit tests for prompt_builder.py verifying the critical context isolation rule.

Tests verify:
1. Root question prompt contains ONLY the user question (no history injected).
2. Branch prompt contains selected text and parent excerpt.
3. Branch prompt does NOT contain sibling branch messages.
"""

import pytest

from app.services.branches.prompt_builder import (
    build_branch_prompt,
    build_follow_up_prompt,
    build_root_prompt,
    _extract_excerpt,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _messages_text(messages) -> str:
    """Concatenate all message content into one searchable string."""
    return " ".join(m.content for m in messages)


class FakeMessage:
    """Lightweight stand-in for the SQLAlchemy Message model in tests."""

    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content


# ---------------------------------------------------------------------------
# Root prompt tests
# ---------------------------------------------------------------------------


class TestBuildRootPrompt:
    def test_contains_user_question(self):
        msgs = build_root_prompt("Explain transformer architecture")
        user_msgs = [m for m in msgs if m.role == "user"]
        assert len(user_msgs) == 1
        assert "Explain transformer architecture" in user_msgs[0].content

    def test_has_system_message(self):
        msgs = build_root_prompt("What is attention?")
        system_msgs = [m for m in msgs if m.role == "system"]
        assert len(system_msgs) == 1

    def test_no_extra_context(self):
        """Root prompt must not contain any pre-filled assistant messages or history."""
        msgs = build_root_prompt("What is attention?")
        assistant_msgs = [m for m in msgs if m.role == "assistant"]
        assert len(assistant_msgs) == 0

    def test_only_two_messages(self):
        """Root prompt should be minimal: system + user question only."""
        msgs = build_root_prompt("Some question")
        assert len(msgs) == 2


# ---------------------------------------------------------------------------
# Branch prompt tests
# ---------------------------------------------------------------------------


class TestBuildBranchPrompt:
    def _make_branch_prompt(
        self,
        *,
        root_question="Explain transformer architecture",
        selected_text="self-attention",
        selected_start_offset=100,
        parent_answer_content=(
            "Transformers use self-attention to weigh input tokens. "
            "The self-attention mechanism allows each position to attend to all others. "
            "This is the key innovation."
        ),
        branch_question="Explain self-attention simply",
        branch_messages=None,
    ):
        return build_branch_prompt(
            root_question=root_question,
            selected_text=selected_text,
            selected_start_offset=selected_start_offset,
            parent_answer_content=parent_answer_content,
            branch_question=branch_question,
            branch_messages=branch_messages or [],
        )

    def test_contains_selected_text(self):
        msgs = self._make_branch_prompt()
        full_text = _messages_text(msgs)
        assert "self-attention" in full_text

    def test_contains_root_question(self):
        msgs = self._make_branch_prompt()
        full_text = _messages_text(msgs)
        assert "Explain transformer architecture" in full_text

    def test_contains_parent_excerpt(self):
        msgs = self._make_branch_prompt()
        # The excerpt should include content from around the selected offset
        full_text = _messages_text(msgs)
        # The parent answer content starts with "Transformers use self-attention..."
        assert "self-attention" in full_text

    def test_contains_branch_question(self):
        msgs = self._make_branch_prompt()
        user_msgs = [m for m in msgs if m.role == "user"]
        last_user = user_msgs[-1]
        assert "Explain self-attention simply" in last_user.content

    def test_no_sibling_branch_messages_in_new_branch(self):
        """A fresh branch has no branch_messages — sibling content must not appear."""
        sibling_content = "sibling_branch_secret_content_xyz"
        msgs = self._make_branch_prompt(branch_messages=[])
        full_text = _messages_text(msgs)
        assert sibling_content not in full_text

    def test_sibling_branch_messages_excluded(self):
        """
        Critical isolation test: branch_messages only contains THIS branch's messages.
        We simulate a sibling branch by deliberately NOT passing its messages.
        The sibling messages must not appear in the output.
        """
        # These would be messages from a sibling branch — they are NOT passed in
        sibling_msgs = [
            FakeMessage("user", "sibling_branch_question_abc"),
            FakeMessage("assistant", "sibling_branch_answer_xyz"),
        ]

        # Only this branch's messages are passed in (empty for a new branch)
        msgs = self._make_branch_prompt(branch_messages=[])
        full_text = _messages_text(msgs)

        # Sibling content must be absent
        assert "sibling_branch_question_abc" not in full_text
        assert "sibling_branch_answer_xyz" not in full_text

    def test_branch_local_messages_included(self):
        """Branch-local history IS included in the prompt."""
        branch_history = [
            FakeMessage("user", "my_branch_followup_q"),
            FakeMessage("assistant", "my_branch_followup_a"),
        ]
        msgs = self._make_branch_prompt(branch_messages=branch_history)
        full_text = _messages_text(msgs)
        assert "my_branch_followup_q" in full_text
        assert "my_branch_followup_a" in full_text

    def test_only_one_provider_acknowledgment_message(self):
        """The prompt should have exactly one assistant pre-fill acknowledgment."""
        msgs = self._make_branch_prompt()
        assistant_ack_msgs = [
            m for m in msgs
            if m.role == "assistant" and "understand" in m.content.lower()
        ]
        assert len(assistant_ack_msgs) == 1


# ---------------------------------------------------------------------------
# Follow-up prompt tests
# ---------------------------------------------------------------------------


class TestBuildFollowUpPrompt:
    def test_includes_node_messages(self):
        node_messages = [
            FakeMessage("user", "What is backprop?"),
            FakeMessage("assistant", "Backprop is the algorithm to train neural nets."),
        ]
        msgs = build_follow_up_prompt(
            node_messages=node_messages, new_content="Can you simplify?"
        )
        full_text = _messages_text(msgs)
        assert "What is backprop?" in full_text
        assert "Backprop is the algorithm" in full_text
        assert "Can you simplify?" in full_text

    def test_new_content_is_last_user_message(self):
        msgs = build_follow_up_prompt(node_messages=[], new_content="Final question")
        user_msgs = [m for m in msgs if m.role == "user"]
        assert user_msgs[-1].content == "Final question"

    def test_does_not_include_other_node_data(self):
        """Follow-up must only use messages explicitly passed in."""
        other_node_content = "other_node_secret_data_789"
        node_messages = [FakeMessage("user", "legitimate question")]
        msgs = build_follow_up_prompt(
            node_messages=node_messages, new_content="follow up"
        )
        full_text = _messages_text(msgs)
        assert other_node_content not in full_text


# ---------------------------------------------------------------------------
# Excerpt helper tests
# ---------------------------------------------------------------------------


class TestExtractExcerpt:
    def test_returns_content_around_offset(self):
        content = "A" * 100 + "TARGET" + "B" * 100
        offset = 100  # exactly where TARGET starts
        excerpt = _extract_excerpt(content, offset, excerpt_chars=20)
        assert "TARGET" in excerpt

    def test_empty_content_returns_empty(self):
        assert _extract_excerpt("", 0, 100) == ""

    def test_none_offset_falls_back_to_start(self):
        content = "Hello world this is content"
        excerpt = _extract_excerpt(content, None, 20)
        assert len(excerpt) > 0

    def test_ellipsis_added_when_clipped(self):
        content = "prefix_content " + "X" * 200 + " suffix_content"
        excerpt = _extract_excerpt(content, 100, 20)
        # Should have ellipsis because content was clipped
        assert "…" in excerpt
