from uuid import UUID

from sqlalchemy.orm import Session

from app.features.flashcards.model import Flashcard


def create_flashcard(
    db: Session,
    flashcard: Flashcard
):
    db.add(flashcard)
    db.commit()
    db.refresh(flashcard)

    return flashcard


def get_flashcards(
    db: Session,
    subject_id: UUID,
    topic_id: UUID | None = None
):
    query = (
        db.query(Flashcard)
        .filter(
            Flashcard.subject_id == subject_id
        )
    )

    if topic_id is not None:
        query = query.filter(
            Flashcard.topic_id == topic_id
        )

    return query.all()


def get_flashcard(
    db: Session,
    flashcard_id: UUID
):
    return (
        db.query(Flashcard)
        .filter(
            Flashcard.id == flashcard_id
        )
        .first()
    )


def update_flashcard(
    db: Session,
    flashcard: Flashcard
):
    db.commit()
    db.refresh(flashcard)

    return flashcard


def delete_flashcard(
    db: Session,
    flashcard: Flashcard
):
    db.delete(flashcard)
    db.commit()



def save_flashcard(
    db: Session,
    subject_id: UUID,
    topic_id: UUID | None,
    question: str,
    answer: str
):
    flashcard = Flashcard(
        subject_id=subject_id,
        topic_id=topic_id,
        question=question,
        answer=answer
    )

    db.add(flashcard)

    return flashcard