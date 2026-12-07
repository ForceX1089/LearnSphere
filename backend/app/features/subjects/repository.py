from uuid import UUID

from sqlalchemy.orm import Session

from app.features.subjects.model import Subject


def create_subject(
    db: Session,
    subject: Subject
):
    db.add(subject)
    db.commit()
    db.refresh(subject)

    return subject


def get_subjects(
    db: Session,
    user_id: UUID
):
    return (
        db.query(Subject)
        .filter(Subject.user_id == user_id)
        .all()
    )


def get_subject(
    db: Session,
    subject_id: UUID,
    user_id: UUID
):
    return (
        db.query(Subject)
        .filter(
            Subject.id == subject_id,
            Subject.user_id == user_id
        )
        .first()
    )


def delete_subject(
    db: Session,
    subject: Subject
):
    db.delete(subject)
    db.commit()


def delete_subject(
    db: Session,
    subject: Subject
):
    db.delete(subject)
    db.commit()