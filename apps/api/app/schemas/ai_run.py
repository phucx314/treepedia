import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AIRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_id: uuid.UUID
    node_id: uuid.UUID
    status: str
    provider: str
    model: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    error_message: str | None = None
    created_at: datetime
    completed_at: datetime | None = None
