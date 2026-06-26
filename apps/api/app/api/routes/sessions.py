from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.session import SessionCreate, SessionRead, SessionWithTree
from app.services.sessions.service import (
    create_new_session,
    get_session_with_tree,
    list_all_sessions,
)

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=SessionRead, status_code=201)
async def create_session(
    body: SessionCreate,
    db: AsyncSession = Depends(get_db),
) -> SessionRead:
    """Create a new learning session."""
    return await create_new_session(db, title=body.title)


@router.get("", response_model=list[SessionRead])
async def list_sessions(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
) -> list[SessionRead]:
    """List recent sessions."""
    return await list_all_sessions(db, limit=limit, offset=offset)


@router.get("/{session_id}", response_model=SessionWithTree)
async def get_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
) -> SessionWithTree:
    """Get a session with its full node/message tree."""
    import uuid

    return await get_session_with_tree(db, uuid.UUID(session_id))
