import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message


async def create_message(
    db: AsyncSession,
    *,
    session_id: uuid.UUID,
    node_id: uuid.UUID,
    role: str,
    content: str,
    metadata: dict | None = None,
) -> Message:
    message = Message(
        id=uuid.uuid4(),
        session_id=session_id,
        node_id=node_id,
        role=role,
        content=content,
        metadata_=metadata,
    )
    db.add(message)
    await db.flush()
    await db.refresh(message)
    return message


async def get_messages_for_node(
    db: AsyncSession, node_id: uuid.UUID
) -> list[Message]:
    result = await db.execute(
        select(Message)
        .where(Message.node_id == node_id)
        .order_by(Message.created_at.asc())
    )
    return list(result.scalars().all())


async def get_message_by_id(
    db: AsyncSession, message_id: uuid.UUID
) -> Message | None:
    result = await db.execute(select(Message).where(Message.id == message_id))
    return result.scalar_one_or_none()
