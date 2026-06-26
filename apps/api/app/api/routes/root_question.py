import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.message import MessageRead
from app.schemas.node import NodeWithMessages
from app.schemas.requests import RootQuestionRequest
from app.services.branches.service import handle_root_question

router = APIRouter(prefix="/sessions", tags=["root-question"])


class RootQuestionResponse(NodeWithMessages):
    pass


@router.post("/{session_id}/root-question", response_model=RootQuestionResponse, status_code=201)
async def post_root_question(
    session_id: str,
    body: RootQuestionRequest,
    db: AsyncSession = Depends(get_db),
) -> RootQuestionResponse:
    """
    Ask the root question for a session.
    Creates the root node, stores user message, calls AI, and returns the node with messages.
    """
    sid = uuid.UUID(session_id)
    node, user_msg, assistant_msg = await handle_root_question(
        db, sid, body.question
    )
    return RootQuestionResponse(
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
