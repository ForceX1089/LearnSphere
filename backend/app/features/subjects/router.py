from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.auth.dependencies import get_current_user
from app.features.subjects import service
from app.features.subjects.schema import (
    SubjectCreate,
    SubjectResponse
)
from app.features.users.model import User

router = APIRouter(
    prefix="/subjects",
    tags=["Subjects"]
)


@router.post(
    "",
    response_model=SubjectResponse
)
def create_subject(
    data: SubjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.create_subject(
        db,
        current_user.id,
        data
    )


@router.get(
    "",
    response_model=list[SubjectResponse]
)
def get_subjects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.get_subjects(
        db,
        current_user.id
    )


@router.get(
    "/{subject_id}",
    response_model=SubjectResponse
)
def get_subject(
    subject_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = service.get_subject(
        db,
        subject_id,
        current_user.id
    )

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    return subject


@router.delete(
    "/{subject_id}"
)
def delete_subject(
    subject_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = service.get_subject(
        db,
        subject_id,
        current_user.id
    )

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    service.delete_subject(db, subject)

    return {
        "message": "Subject deleted successfully"
    }