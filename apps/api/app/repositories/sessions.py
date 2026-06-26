import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.session import Session


async def create_session(db: AsyncSession, title: str = "") -> Session:
    session = Session(id=uuid.uuid4(), title=title)
    db.add(session)
    await db.flush()
    await db.refresh(session)
    return session


async def get_session(db: AsyncSession, session_id: uuid.UUID) -> Session | None:
    result = await db.execute(select(Session).where(Session.id == session_id))
    return result.scalar_one_or_none()


async def list_sessions(
    db: AsyncSession, limit: int = 50, offset: int = 0
) -> list[Session]:
    result = await db.execute(
        select(Session).order_by(Session.created_at.desc()).limit(limit).offset(offset)
    )
    return list(result.scalars().all())
