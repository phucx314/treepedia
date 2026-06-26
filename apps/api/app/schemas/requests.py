import uuid

from pydantic import BaseModel


class RootQuestionRequest(BaseModel):
    question: str


class CreateBranchRequest(BaseModel):
    parentNodeId: uuid.UUID
    sourceMessageId: uuid.UUID
    selectedText: str
    selectedStartOffset: int
    selectedEndOffset: int
    question: str


class FollowUpRequest(BaseModel):
    content: str
