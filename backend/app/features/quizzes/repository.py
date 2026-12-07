from uuid import UUID

from sqlalchemy.orm import Session

from app.features.quizzes.model import Quiz, QuizQuestion


def create_quiz(
    db: Session,
    quiz: Quiz
):
    db.add(quiz)
    db.commit()
    db.refresh(quiz)

    return quiz


def create_question(
    db: Session,
    question: QuizQuestion
):
    db.add(question)
    db.commit()
    db.refresh(question)

    return question


def get_quizzes(
    db: Session,
    subject_id: UUID
):
    return (
        db.query(Quiz)
        .filter(
            Quiz.subject_id == subject_id
        )
        .all()
    )


def get_quiz(
    db: Session,
    quiz_id: UUID
):
    return (
        db.query(Quiz)
        .filter(
            Quiz.id == quiz_id
        )
        .first()
    )


def get_questions(
    db: Session,
    quiz_id: UUID
):
    return (
        db.query(QuizQuestion)
        .filter(
            QuizQuestion.quiz_id == quiz_id
        )
        .all()
    )


def get_question(
    db: Session,
    question_id: UUID
):
    return (
        db.query(QuizQuestion)
        .filter(
            QuizQuestion.id == question_id
        )
        .first()
    )


def update_quiz_score(
    db: Session,
    quiz: Quiz,
    score: int
):
    quiz.score = score

    db.commit()
    db.refresh(quiz)

    return quiz


def delete_quiz(
    db: Session,
    quiz: Quiz
):
    db.delete(quiz)
    db.commit()