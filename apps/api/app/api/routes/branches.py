import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.message import MessageRead
from app.schemas.node import NodeWithMessages
from app.schemas.requests import CreateBranchRequest
from app.services.branches.service import create_branch

router = APIRouter(prefix="/sessions", tags=["branches"])


class BranchResponse(NodeWithMessages):
    pass


@router.post("/{session_id}/branches", response_model=BranchResponse, status_code=201)
async def post_create_branch(
    session_id: str,
    body: CreateBranchRequest,
    db: AsyncSession = Depends(get_db),
) -> BranchResponse:
    """
    Create a branch node from a highlighted section of a parent answer.
    Calls AI with isolated context (no sibling branch messages).
    """
    sid = uuid.UUID(session_id)
    node, user_msg, assistant_msg = await create_branch(db, sid, body)
    return BranchResponse(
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
        messages=[
            MessageRead.model_validate(user_msg),
            MessageRead.model_validate(assistant_msg),
        ],
    )
