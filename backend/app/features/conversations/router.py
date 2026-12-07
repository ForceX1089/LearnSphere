from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.features.conversations import service

from app.features.conversations.schema import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse
)
from app.features.ai import service as ai_service
from app.features.conversations.schema import ChatMessage
from app.features.auth.dependencies import get_current_user
from app.features.users.model import User


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)


@router.post(
    "",
    response_model=ConversationResponse
)
def create_conversation(
    data: ConversationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.create_conversation(
        db=db,
        user_id=current_user.id,
        subject_id=data.subject_id,
        document_id=data.document_id,
        title=data.title
    )


@router.get(
    "/subject/{subject_id}",
    response_model=list[ConversationResponse]
)
def get_conversations_by_subject(
    subject_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.get_conversations_by_subject(
        db,
        current_user.id,
        subject_id
    )


@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse
)
def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = service.get_conversation(
        db,
        conversation_id
    )

    if not conversation or conversation.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return conversation


@router.post(
    "/{conversation_id}/messages",
    response_model=MessageResponse
)
def add_message(
    conversation_id: UUID,
    data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = service.get_conversation(
        db,
        conversation_id
    )

    if not conversation or conversation.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    if data.role not in ["user", "assistant"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid message role"
        )

    return service.add_message(
        db=db,
        conversation_id=conversation_id,
        role=data.role,
        content=data.content
    )


@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse]
)
def get_messages(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = service.get_conversation(
        db,
        conversation_id
    )

    if not conversation or conversation.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return service.get_messages(
        db,
        conversation_id
    )

@router.post(
    "/{conversation_id}/chat"
)
def chat(
    conversation_id: UUID,
    data: ChatMessage,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = service.get_conversation(
        db,
        conversation_id
    )

    if not conversation or conversation.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    if not data.content.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    return ai_service.chat(
        db=db,
        conversation=conversation,
        question=data.content
    )