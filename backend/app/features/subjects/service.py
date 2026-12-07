from uuid import UUID

from sqlalchemy.orm import Session

from app.features.subjects import repository
from app.features.subjects.model import Subject
from app.features.subjects.schema import SubjectCreate


def create_subject(
    db: Session,
    user_id: UUID,
    data: SubjectCreate
):
    subject = Subject(
        user_id=user_id,
        **data.model_dump()
    )

    return repository.create_subject(db, subject)


def get_subjects(
    db: Session,
    user_id: UUID
):
    return repository.get_subjects(db, user_id)


def get_subject(
    db: Session,
    subject_id: UUID,
    user_id: UUID
):
    return repository.get_subject(
        db,
        subject_id,
        user_id
    )


def delete_subject(
    db: Session,
    subject: Subject
):
    return repository.delete_subject(db, subject)


def delete_subject(
    db: Session,
    subject: Subject
):
    repository.delete_subject(db, subject)