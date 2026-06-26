import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.message import MessageRead


class NodeCreate(BaseModel):
    session_id: uuid.UUID
    parent_node_id: uuid.UUID | None = None
    source_message_id: uuid.UUID | None = None
    type: str = "root"
    title: str = ""
    selected_text: str | None = None
    selected_start_offset: int | None = None
    selected_end_offset: int | None = None


class NodeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_id: uuid.UUID
    parent_node_id: uuid.UUID | None = None
    source_message_id: uuid.UUID | None = None
    type: str
    title: str
    selected_text: str | None = None
    selected_start_offset: int | None = None
    selected_end_offset: int | None = None
    created_at: datetime
    updated_at: datetime


class NodeWithMessages(NodeRead):
    messages: list[MessageRead] = []
