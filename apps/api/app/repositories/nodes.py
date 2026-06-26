import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.node import Node


async def create_node(
    db: AsyncSession,
    *,
    session_id: uuid.UUID,
    type: str,
    title: str = "",
    parent_node_id: uuid.UUID | None = None,
    source_message_id: uuid.UUID | None = None,
    selected_text: str | None = None,
    selected_start_offset: int | None = None,
    selected_end_offset: int | None = None,
) -> Node:
    node = Node(
        id=uuid.uuid4(),
        session_id=session_id,
        type=type,
        title=title,
        parent_node_id=parent_node_id,
        source_message_id=source_message_id,
        selected_text=selected_text,
        selected_start_offset=selected_start_offset,
        selected_end_offset=selected_end_offset,
    )
    db.add(node)
    await db.flush()
    await db.refresh(node)
    return node


async def get_node(db: AsyncSession, node_id: uuid.UUID) -> Node | None:
    result = await db.execute(select(Node).where(Node.id == node_id))
    return result.scalar_one_or_none()


async def get_nodes_for_session(
    db: AsyncSession, session_id: uuid.UUID
) -> list[Node]:
    result = await db.execute(
        select(Node)
        .where(Node.session_id == session_id)
        .order_by(Node.created_at.asc())
    )
    return list(result.scalars().all())


async def get_root_node_for_session(
    db: AsyncSession, session_id: uuid.UUID
) -> Node | None:
    result = await db.execute(
        select(Node).where(
            Node.session_id == session_id, Node.type == "root"
        )
    )
    return result.scalar_one_or_none()


async def update_node_title(
    db: AsyncSession, node_id: uuid.UUID, title: str
) -> Node | None:
    node = await get_node(db, node_id)
    if node is None:
        return None
    node.title = title
    db.add(node)
    await db.flush()
    await db.refresh(node)
    return node
