from uuid import UUID

from sqlalchemy.orm import Session

from app.features.cvs.model import CV


def create_cv(
    db: Session,
    cv: CV
):
    db.add(cv)
    db.commit()
    db.refresh(cv)

    return cv


def get_cvs(
    db: Session,
    user_id: UUID
):
    return (
        db.query(CV)
        .filter(CV.user_id == user_id)
        .order_by(CV.created_at.desc())
        .all()
    )


def get_cv(
    db: Session,
    cv_id: UUID,
    user_id: UUID
):
    return (
        db.query(CV)
        .filter(
            CV.id == cv_id,
            CV.user_id == user_id
        )
        .first()
    )


def get_cv_by_id(
    db: Session,
    cv_id: UUID
):
    return (
        db.query(CV)
        .filter(CV.id == cv_id)
        .first()
    )


def delete_cv(
    db: Session,
    cv: CV
):
    db.delete(cv)
    db.commit()