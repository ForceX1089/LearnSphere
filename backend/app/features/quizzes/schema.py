from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# Création d'une question
# ============================================================

class QuizQuestionCreate(BaseModel):
    question: str

    answer_a: str
    answer_b: str
    answer_c: str
    answer_d: str

    correct_answer: str = Field(
        pattern="^[ABCD]$"
    )

    explanation: str | None = None


# ============================================================
# Question envoyée à l'étudiant
# IMPORTANT :
# correct_answer et explanation ne sont PAS présents
# ============================================================

class QuizQuestionResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID
    quiz_id: UUID

    question: str

    answer_a: str
    answer_b: str
    answer_c: str
    answer_d: str


# ============================================================
# Création d'un quiz
# ============================================================

class QuizCreate(BaseModel):
    subject_id: UUID

    topic_id: UUID | None = None

    title: str

    difficulty: str | None = None

    questions: list[QuizQuestionCreate]


# ============================================================
# Informations générales du quiz
# ============================================================

class QuizResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID

    subject_id: UUID
    topic_id: UUID | None

    title: str
    difficulty: str | None

    score: int | None

    created_at: datetime
    updated_at: datetime


# ============================================================
# Quiz complet envoyé à l'étudiant
# ============================================================

class QuizDetailResponse(QuizResponse):
    questions: list[QuizQuestionResponse]


# ============================================================
# Réponse envoyée par l'étudiant
# ============================================================

class QuizAnswer(BaseModel):
    question_id: UUID

    answer: str = Field(
        pattern="^[ABCD]$"
    )


class QuizSubmit(BaseModel):
    answers: list[QuizAnswer]


# ============================================================
# Correction d'une question
# Envoyée APRÈS la soumission
# ============================================================

class QuestionCorrection(BaseModel):
    question_id: UUID

    selected_answer: str

    correct_answer: str

    is_correct: bool

    explanation: str | None


# ============================================================
# Résultat final
# ============================================================

class QuizResult(BaseModel):
    quiz_id: UUID

    score: int

    total_questions: int

    correct_answers: int

    corrections: list[QuestionCorrection]



class SaveQuizQuestion(BaseModel):
    question: str

    answer_a: str
    answer_b: str
    answer_c: str
    answer_d: str

    correct_answer: str
    explanation: str


class SaveQuizRequest(BaseModel):
    subject_id: UUID | None = None

    title: str

    questions: list[SaveQuizQuestion]