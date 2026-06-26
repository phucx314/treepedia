import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.message import Message
from app.models.node import Node
from app.repositories import (
    create_ai_run,
    create_message,
    create_node,
    get_message_by_id,
    get_messages_for_node,
    get_node,
    get_nodes_for_session,
    update_ai_run,
    update_node_title,
)
from app.schemas.requests import CreateBranchRequest, FollowUpRequest
from app.services.ai.factory import get_ai_provider
from app.services.branches.prompt_builder import (
    build_branch_prompt,
    build_follow_up_prompt,
    build_root_prompt,
)


async def handle_root_question(
    db: AsyncSession,
    session_id: uuid.UUID,
    question: str,
) -> tuple[Node, Message, Message]:
    """
    Create root node, persist user message, call AI, persist assistant message.
    Returns (node, user_message, assistant_message).
    """
    # Check session has no root node already
    from app.repositories.nodes import get_root_node_for_session

    existing_root = await get_root_node_for_session(db, session_id)
    if existing_root is not None:
        raise HTTPException(
            status_code=409,
            detail="Session already has a root question.",
        )

    provider = get_ai_provider()
    messages_for_ai = build_root_prompt(question)

    # Create root node (title set after AI responds)
    node = await create_node(
        db,
        session_id=session_id,
        type="root",
        title="",
    )

    # Persist user message
    user_msg = await create_message(
        db,
        session_id=session_id,
        node_id=node.id,
        role="user",
        content=question,
    )

    # Create audit record
    ai_run = await create_ai_run(
        db,
        session_id=session_id,
        node_id=node.id,
        provider=provider.provider_name if hasattr(provider, "provider_name") else "unknown",
        model=getattr(provider, "_strong_model", settings.AI_PROVIDER),
        status="running",
    )

    # Call AI
    try:
        response = await provider.generate(messages_for_ai)
    except Exception as exc:
        await update_ai_run(
            db,
            ai_run.id,
            status="error",
            error_message=str(exc),
        )
        raise HTTPException(status_code=502, detail=f"AI provider error: {exc}") from exc

    # Persist assistant message
    assistant_msg = await create_message(
        db,
        session_id=session_id,
        node_id=node.id,
        role="assistant",
        content=response.content,
        metadata={"provider": response.provider, "model": response.model},
    )

    # Generate title
    try:
        title = await provider.generate_title(question)
    except Exception:
        title = question[:80]

    await update_node_title(db, node.id, title)
    node.title = title

    # Update audit record
    await update_ai_run(
        db,
        ai_run.id,
        status="completed",
        prompt_tokens=response.prompt_tokens,
        completion_tokens=response.completion_tokens,
    )

    return node, user_msg, assistant_msg


async def create_branch(
    db: AsyncSession,
    session_id: uuid.UUID,
    req: CreateBranchRequest,
) -> tuple[Node, Message, Message]:
    """
    Create a branch node from a highlighted section of a parent answer.
    Returns (branch_node, user_message, assistant_message).
    """
    # Enforce branch limit
    all_nodes = await get_nodes_for_session(db, session_id)
    branch_count = sum(1 for n in all_nodes if n.type == "branch")
    if branch_count >= settings.MAX_BRANCHES_PER_SESSION:
        raise HTTPException(
            status_code=422,
            detail=f"Maximum branches per session ({settings.MAX_BRANCHES_PER_SESSION}) reached.",
        )

    # Resolve parent node and source message
    parent_node = await get_node(db, req.parentNodeId)
    if parent_node is None or parent_node.session_id != session_id:
        raise HTTPException(status_code=404, detail="Parent node not found.")

    source_message = await get_message_by_id(db, req.sourceMessageId)
    if source_message is None:
        raise HTTPException(status_code=404, detail="Source message not found.")

    # Get root question
    root_node = next((n for n in all_nodes if n.type == "root"), None)
    root_messages = await get_messages_for_node(db, root_node.id) if root_node else []
    root_question = next(
        (m.content for m in root_messages if m.role == "user"), ""
    )

    provider = get_ai_provider()

    # Build context-isolated branch prompt
    prompt_messages = build_branch_prompt(
        root_question=root_question,
        selected_text=req.selectedText,
        selected_start_offset=req.selectedStartOffset,
        parent_answer_content=source_message.content,
        branch_question=req.question,
        branch_messages=[],  # New branch — no prior branch history yet
    )

    # Create branch node
    node = await create_node(
        db,
        session_id=session_id,
        type="branch",
        title="",
        parent_node_id=req.parentNodeId,
        source_message_id=req.sourceMessageId,
        selected_text=req.selectedText,
        selected_start_offset=req.selectedStartOffset,
        selected_end_offset=req.selectedEndOffset,
    )

    # Persist user message
    user_msg = await create_message(
        db,
        session_id=session_id,
        node_id=node.id,
        role="user",
        content=req.question,
    )

    # Audit record
    ai_run = await create_ai_run(
        db,
        session_id=session_id,
        node_id=node.id,
        provider=provider.provider_name if hasattr(provider, "provider_name") else "unknown",
        model=getattr(provider, "_strong_model", settings.AI_PROVIDER),
        status="running",
    )

    # Call AI
    try:
        response = await provider.generate(prompt_messages)
    except Exception as exc:
        await update_ai_run(db, ai_run.id, status="error", error_message=str(exc))
        raise HTTPException(status_code=502, detail=f"AI provider error: {exc}") from exc

    # Persist assistant message
    assistant_msg = await create_message(
        db,
        session_id=session_id,
        node_id=node.id,
        role="assistant",
        content=response.content,
        metadata={"provider": response.provider, "model": response.model},
    )

    # Generate branch title from selected text
    try:
        title = await provider.generate_title(req.selectedText)
    except Exception:
        title = req.selectedText[:80]

    await update_node_title(db, node.id, title)
    node.title = title

    await update_ai_run(
        db,
        ai_run.id,
        status="completed",
        prompt_tokens=response.prompt_tokens,
        completion_tokens=response.completion_tokens,
    )

    return node, user_msg, assistant_msg


async def add_follow_up_message(
    db: AsyncSession,
    session_id: uuid.UUID,
    node_id: uuid.UUID,
    req: FollowUpRequest,
) -> tuple[Message, Message]:
    """
    Add a follow-up user message to an existing node and get an AI reply.
    Context is STRICTLY limited to messages from THIS node only.
    Returns (user_message, assistant_message).
    """
    node = await get_node(db, node_id)
    if node is None or node.session_id != session_id:
        raise HTTPException(status_code=404, detail="Node not found.")

    # Fetch ONLY this node's messages — critical isolation
    node_messages = await get_messages_for_node(db, node_id)

    provider = get_ai_provider()
    prompt_messages = build_follow_up_prompt(
        node_messages=node_messages,
        new_content=req.content,
    )

    # Persist user message first
    user_msg = await create_message(
        db,
        session_id=session_id,
        node_id=node_id,
        role="user",
        content=req.content,
    )

    # Audit record
    ai_run = await create_ai_run(
        db,
        session_id=session_id,
        node_id=node_id,
        provider=provider.provider_name if hasattr(provider, "provider_name") else "unknown",
        model=getattr(provider, "_strong_model", settings.AI_PROVIDER),
        status="running",
    )

    try:
        response = await provider.generate(prompt_messages)
    except Exception as exc:
        await update_ai_run(db, ai_run.id, status="error", error_message=str(exc))
        raise HTTPException(status_code=502, detail=f"AI provider error: {exc}") from exc

    assistant_msg = await create_message(
        db,
        session_id=session_id,
        node_id=node_id,
        role="assistant",
        content=response.content,
        metadata={"provider": response.provider, "model": response.model},
    )

    await update_ai_run(
        db,
        ai_run.id,
        status="completed",
        prompt_tokens=response.prompt_tokens,
        completion_tokens=response.completion_tokens,
    )

    return user_msg, assistant_msg
