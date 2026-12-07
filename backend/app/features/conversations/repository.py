from uuid import UUID

from sqlalchemy.orm import Session

from app.features.conversations.model import (
    Conversation,
    Message
)


def create_conversation(
    db: Session,
    conversation: Conversation
):
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_conversation(
    db: Session,
    conversation_id: UUID
):
    return (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id
        )
        .first()
    )


def get_conversations_by_subject(
    db: Session,
    user_id: UUID,
    subject_id: UUID
):
    return (
        db.query(Conversation)
        .filter(
            Conversation.user_id == user_id,
            Conversation.subject_id == subject_id
        )
        .order_by(Conversation.updated_at.desc())
        .all()
    )


def create_message(
    db: Session,
    message: Message
):
    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def get_messages(
    db: Session,
    conversation_id: UUID
):
    return (
        db.query(Message)
        .filter(
            Message.conversation_id == conversation_id
        )
        .order_by(Message.created_at.asc())
        .all()
    )