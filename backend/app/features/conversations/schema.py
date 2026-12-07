from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ConversationCreate(BaseModel):
    subject_id: UUID | None = None
    document_id: UUID | None = None
    title: str | None = None


class ConversationResponse(BaseModel):
    id: UUID
    user_id: UUID
    subject_id: UUID | None
    document_id: UUID | None
    title: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MessageCreate(BaseModel):
    role: str
    content: str


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    content: str