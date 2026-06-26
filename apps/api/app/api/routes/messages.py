import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.message import MessageRead
from app.schemas.requests import FollowUpRequest
from app.services.branches.service import add_follow_up_message

router = APIRouter(prefix="/sessions", tags=["messages"])


class FollowUpResponse(MessageRead):
    """Response containing the assistant's follow-up answer."""

    user_message: MessageRead


@router.post(
    "/{session_id}/nodes/{node_id}/messages",
    status_code=201,
)
async def post_follow_up(
    session_id: str,
    node_id: str,
    body: FollowUpRequest,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Add a follow-up message to an existing node.
    Context is STRICTLY limited to messages from this node only.
    """
    sid = uuid.UUID(session_id)
    nid = uuid.UUID(node_id)
    user_msg, assistant_msg = await add_follow_up_message(db, sid, nid, body)
    return {
        "user_message": MessageRead.model_validate(user_msg).model_dump(),
        "assistant_message": MessageRead.model_validate(assistant_msg).model_dump(),
    }
