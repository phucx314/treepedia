import uuid

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.messages import get_messages_for_node
from app.repositories.nodes import get_nodes_for_session
from app.repositories.sessions import create_session, get_session, list_sessions
from app.schemas.message import MessageRead
from app.schemas.node import NodeWithMessages
from app.schemas.session import SessionRead, SessionWithTree


async def create_new_session(db: AsyncSession, title: str = "") -> SessionRead:
    session = await create_session(db, title=title)
    return SessionRead.model_validate(session)


async def get_session_with_tree(
    db: AsyncSession, session_id: uuid.UUID
) -> SessionWithTree:
    session = await get_session(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found.")

    nodes = await get_nodes_for_session(db, session_id)

    node_schemas = []
    for node in nodes:
        messages = await get_messages_for_node(db, node.id)
        node_schemas.append(
            NodeWithMessages(
                id=node.id,
                session_id=node.session_id,
                parent_node_id=node.parent_node_id,
                source_message_id=node.source_message_id,
                type=node.type,
                title=node.title,
                selected_text=node.selected_text,
                selected_start_offset=node.selected_start_offset,
                selected_end_offset=node.selected_end_offset,
                created_at=node.created_at,
                updated_at=node.updated_at,
                messages=[MessageRead.model_validate(m) for m in messages],
            )
        )

    return SessionWithTree(
        id=session.id,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at,
        nodes=node_schemas,
    )


async def list_all_sessions(
    db: AsyncSession, limit: int = 50, offset: int = 0
) -> list[SessionRead]:
    sessions = await list_sessions(db, limit=limit, offset=offset)
    return [SessionRead.model_validate(s) for s in sessions]
