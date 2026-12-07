from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.quizzes import service
from app.features.quizzes.schema import (
    QuizCreate,
    QuizDetailResponse,
    QuizResponse,
    QuizResult,
    QuizSubmit,
    SaveQuizRequest
)
from app.features.auth.dependencies import get_current_user
from app.features.user_topic_progress import service as progress_service
from app.features.user_topic_progress.schema import ProgressUpdate
from app.features.users.model import User


router = APIRouter(
    prefix="/quizzes",
    tags=["Quizzes"]
)


# ============================================================
# CREATE
# ============================================================

@router.post(
    "",
    response_model=QuizResponse
)
def create_quiz(
    data: QuizCreate,
    db: Session = Depends(get_db)
):
    return service.create_quiz(
        db,
        data
    )


# ============================================================
# GET QUIZZES BY SUBJECT
# ============================================================

@router.get(
    "/subject/{subject_id}",
    response_model=list[QuizResponse]
)
def get_quizzes(
    subject_id: UUID,
    db: Session = Depends(get_db)
):
    return service.get_quizzes(
        db,
        subject_id
    )


# ============================================================
# GET QUIZ
# ============================================================

@router.get(
    "/{quiz_id}",
    response_model=QuizDetailResponse
)
def get_quiz(
    quiz_id: UUID,
    db: Session = Depends(get_db)
):
    quiz = service.get_quiz(
        db,
        quiz_id
    )

    if not quiz:
        raise HTTPException(
            status_code=404,
            detail="Quiz not found"
        )

    questions = service.get_questions(
        db,
        quiz_id
    )

    return {
        **quiz.__dict__,
        "questions": questions
    }


# ============================================================
# SUBMIT QUIZ
# ============================================================

@router.post(
    "/{quiz_id}/submit",
    response_model=QuizResult
)
def submit_quiz(
    quiz_id: UUID,
    data: QuizSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quiz = service.get_quiz(
        db,
        quiz_id
    )

    if not quiz:
        raise HTTPException(
            status_code=404,
            detail="Quiz not found"
        )

    result = service.submit_quiz(
        db,
        quiz_id,
        data
    )

    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Quiz has no questions"
        )

    if quiz.topic_id is not None:
        progress = progress_service.get_or_create_progress(
            db,
            current_user.id,
            quiz.topic_id
        )
        progress_service.update_progress(
            db,
            progress,
            ProgressUpdate(mastery_level=result["score"])
        )

    return result


# ============================================================
# DELETE
# ============================================================

@router.delete(
    "/{quiz_id}"
)
def delete_quiz(
    quiz_id: UUID,
    db: Session = Depends(get_db)
):
    quiz = service.get_quiz(
        db,
        quiz_id
    )

    if not quiz:
        raise HTTPException(
            status_code=404,
            detail="Quiz not found"
        )

    service.delete_quiz(
        db,
        quiz
    )

    return {
        "message": "Quiz deleted successfully"
    }


@router.post("/save-generated")
def save_generated_quiz(
    data: SaveQuizRequest,
    db: Session = Depends(get_db)
):
    return service.save_generated_quiz(
        db=db,
        subject_id=data.subject_id,
        title=data.title,
        questions=data.questions
    )