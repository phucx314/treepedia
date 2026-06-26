import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MessageCreate(BaseModel):
    content: str
    role: str = "user"


class MessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_id: uuid.UUID
    node_id: uuid.UUID
    role: str
    content: str
    metadata_: dict | None = None
    created_at: datetime
