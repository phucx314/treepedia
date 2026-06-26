import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict


class SessionCreate(BaseModel):
    title: str = ""


class SessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


# Import NodeRead here — after SessionRead is defined — to avoid circular imports
# at module level. SessionWithTree is rebuilt so Pydantic resolves the forward ref.
from app.schemas.node import NodeWithMessages  # noqa: E402


class SessionWithTree(SessionRead):
    nodes: list[NodeWithMessages] = []
