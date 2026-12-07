from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.features.quizzes import repository
from app.features.quizzes.model import Quiz, QuizQuestion
from app.features.quizzes.schema import (
    QuizCreate,
    QuizSubmit
)


def create_quiz(
    db: Session,
    data: QuizCreate
):
    quiz = Quiz(
        id=uuid4(),

        subject_id=data.subject_id,
        topic_id=data.topic_id,

        title=data.title,
        difficulty=data.difficulty
    )

    repository.create_quiz(
        db,
        quiz
    )

    for question_data in data.questions:

        question = QuizQuestion(
            id=uuid4(),

            quiz_id=quiz.id,

            question=question_data.question,

            answer_a=question_data.answer_a,
            answer_b=question_data.answer_b,
            answer_c=question_data.answer_c,
            answer_d=question_data.answer_d,

            correct_answer=question_data.correct_answer,

            explanation=question_data.explanation
        )

        repository.create_question(
            db,
            question
        )

    return quiz


def get_quizzes(
    db: Session,
    subject_id: UUID
):
    return repository.get_quizzes(
        db,
        subject_id
    )


def get_quiz(
    db: Session,
    quiz_id: UUID
):
    return repository.get_quiz(
        db,
        quiz_id
    )


def get_questions(
    db: Session,
    quiz_id: UUID
):
    return repository.get_questions(
        db,
        quiz_id
    )


def submit_quiz(
    db: Session,
    quiz_id: UUID,
    data: QuizSubmit
):
    questions = repository.get_questions(
        db,
        quiz_id
    )

    if not questions:
        return None

    correct_answers = 0
    corrections = []

    question_map = {
        question.id: question
        for question in questions
    }

    for answer in data.answers:

        question = question_map.get(
            answer.question_id
        )

        if not question:
            continue

        is_correct = (
            answer.answer ==
            question.correct_answer
        )

        if is_correct:
            correct_answers += 1

        corrections.append({
            "question_id": question.id,
            "selected_answer": answer.answer,
            "correct_answer": question.correct_answer,
            "is_correct": is_correct,
            "explanation": question.explanation
        })

    total_questions = len(questions)

    score = round(
        (correct_answers / total_questions) * 100
    )

    quiz = repository.get_quiz(
        db,
        quiz_id
    )

    repository.update_quiz_score(
        db,
        quiz,
        score
    )

    return {
        "quiz_id": quiz_id,
        "score": score,
        "total_questions": total_questions,
        "correct_answers": correct_answers,
        "corrections": corrections
    }


def delete_quiz(
    db: Session,
    quiz: Quiz
):
    repository.delete_quiz(
        db,
        quiz
    )

def save_generated_quiz(
    db,
    subject_id,
    title,
    questions
):
    quiz = Quiz(
        subject_id=subject_id,
        title=title,
        score=0
    )

    db.add(quiz)
    db.flush()

    for question in questions:

        quiz_question = QuizQuestion(
            quiz_id=quiz.id,
            question=question.question,
            answer_a=question.answer_a,
            answer_b=question.answer_b,
            answer_c=question.answer_c,
            answer_d=question.answer_d,
            correct_answer=question.correct_answer,
            explanation=question.explanation
        )

        db.add(quiz_question)

    db.commit()
    db.refresh(quiz)

    return quiz