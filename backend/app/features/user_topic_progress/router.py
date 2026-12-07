from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.auth.dependencies import get_current_user
from app.features.user_topic_progress import service
from app.features.user_topic_progress.schema import (
    ProgressResponse,
    ProgressUpdate
)
from app.features.users.model import User


router = APIRouter(
    prefix="/topics",
    tags=["Topic Progress"]
)


@router.get(
    "/subject/{subject_id}/progress",
    response_model=list[ProgressResponse]
)
def get_subject_progress(
    subject_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.get_progress_by_subject(
        db,
        current_user.id,
        subject_id
    )


@router.get(
    "/{topic_id}/progress",
    response_model=ProgressResponse
)
def get_progress(
    topic_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return service.get_or_create_progress(
        db,
        current_user.id,
        topic_id
    )


@router.put(
    "/{topic_id}/progress",
    response_model=ProgressResponse
)
def update_progress(
    topic_id: UUID,
    data: ProgressUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    progress = service.get_or_create_progress(
        db,
        current_user.id,
        topic_id
    )

    return service.update_progress(
        db,
        progress,
        data
    )