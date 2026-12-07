from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.ai import service
from app.features.ai.schema import (
    AIQuestion,
    QuizGenerationRequest,
    SummaryRequest,
    TopicQuizGenerationRequest
)
from app.features.quizzes.schema import QuizDetailResponse



router = APIRouter(
    prefix="/ai",
    tags=["AI"]
)


@router.post("/ask")
def ask_question(
    data: AIQuestion
):
    return service.ask_question(
        question=data.question,
        subject_id=data.subject_id,
        document_id=data.document_id,
        n_results=data.n_results
    )


@router.post("/generate-quiz")
def generate_quiz(
    data: QuizGenerationRequest
):
    quiz = service.create_ai_quiz(
        subject_id=data.subject_id,
        document_id=data.document_id,
        number_of_questions=data.number_of_questions
    )

    return quiz


@router.post(
    "/generate-subject-quiz",
    response_model=QuizDetailResponse
)
def generate_subject_quiz(
    data: QuizGenerationRequest,
    db: Session = Depends(get_db)
):
    if data.subject_id is None:
        raise HTTPException(
            status_code=400,
            detail="Une matière doit être spécifiée."
        )

    try:
        return service.create_ai_subject_quiz(
            db=db,
            subject_id=data.subject_id,
            number_of_questions=data.number_of_questions
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post(
    "/generate-topic-quiz",
    response_model=QuizDetailResponse
)
def generate_topic_quiz(
    data: TopicQuizGenerationRequest,
    db: Session = Depends(get_db)
):
    try:
        return service.create_ai_topic_quiz(
            db=db,
            topic_id=data.topic_id,
            number_of_questions=data.number_of_questions
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/generate-summary")
def generate_summary(
    data: SummaryRequest
):
    return service.generate_summary(
        subject_id=data.subject_id,
        document_id=data.document_id
    )