from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.flashcards import service
from app.features.flashcards.schema import (
    FlashcardCreate,
    FlashcardResponse,
    FlashcardUpdate,
    FlashcardGenerationRequest,
    SaveGeneratedFlashcardsRequest
)


router = APIRouter(
    prefix="/flashcards",
    tags=["Flashcards"]
)


@router.post(
    "",
    response_model=FlashcardResponse
)
def create_flashcard(
    data: FlashcardCreate,
    db: Session = Depends(get_db)
):
    return service.create_flashcard(
        db,
        data
    )


@router.get(
    "/subject/{subject_id}",
    response_model=list[FlashcardResponse]
)
def get_flashcards(
    subject_id: UUID,
    topic_id: UUID | None = None,
    db: Session = Depends(get_db)
):
    return service.get_flashcards(
        db,
        subject_id,
        topic_id
    )


@router.get(
    "/{flashcard_id}",
    response_model=FlashcardResponse
)
def get_flashcard(
    flashcard_id: UUID,
    db: Session = Depends(get_db)
):
    flashcard = service.get_flashcard(
        db,
        flashcard_id
    )

    if not flashcard:
        raise HTTPException(
            status_code=404,
            detail="Flashcard not found"
        )

    return flashcard


@router.put(
    "/{flashcard_id}",
    response_model=FlashcardResponse
)
def update_flashcard(
    flashcard_id: UUID,
    data: FlashcardUpdate,
    db: Session = Depends(get_db)
):
    flashcard = service.get_flashcard(
        db,
        flashcard_id
    )

    if not flashcard:
        raise HTTPException(
            status_code=404,
            detail="Flashcard not found"
        )

    return service.update_flashcard(
        db,
        flashcard,
        data
    )


@router.delete(
    "/{flashcard_id}"
)
def delete_flashcard(
    flashcard_id: UUID,
    db: Session = Depends(get_db)
):
    flashcard = service.get_flashcard(
        db,
        flashcard_id
    )

    if not flashcard:
        raise HTTPException(
            status_code=404,
            detail="Flashcard not found"
        )

    service.delete_flashcard(
        db,
        flashcard
    )

    return {
        "message": "Flashcard deleted successfully"
    }


@router.post("/generate-flashcards")
def generate_flashcards_endpoint(
    data: FlashcardGenerationRequest
):
    return service.create_ai_flashcards(
        subject_id=data.subject_id,
        document_id=data.document_id,
        number_of_flashcards=data.number_of_flashcards
    )


@router.post("/save-generated")
def save_generated_flashcards(
    data: SaveGeneratedFlashcardsRequest,
    db: Session = Depends(get_db)
):
    return service.save_generated_flashcards(
        db=db,
        data=data
    )