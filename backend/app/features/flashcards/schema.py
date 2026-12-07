from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field,model_validator


class FlashcardCreate(BaseModel):
    subject_id: UUID

    topic_id: UUID | None = None

    question: str

    answer: str



class FlashcardUpdate(BaseModel):
    topic_id: UUID | None = None

    question: str | None = None

    answer: str | None = None


class FlashcardResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID

    subject_id: UUID
    topic_id: UUID | None

    question: str
    answer: str

    created_at: datetime
    updated_at: datetime


class FlashcardGenerationRequest(BaseModel):
    document_id: UUID | None = None
    subject_id: UUID | None = None

    number_of_flashcards: int = Field(
        default=10,
        ge=1,
        le=30
    )

    @model_validator(mode="after")
    def validate_target(self):
        if self.document_id is None and self.subject_id is None:
            raise ValueError(
                "A document or a subject must be specified"
            )
        return self

class GeneratedFlashcard(BaseModel):
    question: str
    answer: str


class GeneratedFlashcards(BaseModel):
    flashcards: list[GeneratedFlashcard]



class SaveFlashcard(BaseModel):
    question: str
    answer: str


class SaveGeneratedFlashcardsRequest(BaseModel):
    subject_id: UUID
    topic_id: UUID | None = None

    flashcards: list[SaveFlashcard]