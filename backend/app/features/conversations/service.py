from uuid import UUID

from sqlalchemy.orm import Session

from app.features.conversations import repository
from app.features.conversations.model import (
    Conversation,
    Message
)


def create_conversation(
    db: Session,
    user_id: UUID,
    subject_id: UUID | None = None,
    document_id: UUID | None = None,
    title: str | None = None
):
    conversation = Conversation(
        user_id=user_id,
        subject_id=subject_id,
        document_id=document_id,
        title=title
    )

    return repository.create_conversation(
        db,
        conversation
    )


def get_conversation(
    db: Session,
    conversation_id: UUID
):
    return repository.get_conversation(
        db,
        conversation_id
    )


def get_conversations_by_subject(
    db: Session,
    user_id: UUID,
    subject_id: UUID
):
    return repository.get_conversations_by_subject(
        db,
        user_id,
        subject_id
    )


def add_message(
    db: Session,
    conversation_id: UUID,
    role: str,
    content: str
):
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )

    return repository.create_message(
        db,
        message
    )


def get_messages(
    db: Session,
    conversation_id: UUID
):
    return repository.get_messages(
        db,
        conversation_id
    )