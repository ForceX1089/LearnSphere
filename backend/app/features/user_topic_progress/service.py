from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from app.features.user_topic_progress import repository
from app.features.user_topic_progress.model import UserTopicProgress
from app.features.user_topic_progress.schema import ProgressUpdate


def get_or_create_progress(
    db: Session,
    user_id: UUID,
    topic_id: UUID
):
    progress = repository.get_progress(
        db,
        user_id,
        topic_id
    )

    if progress:
        return progress

    progress = UserTopicProgress(
        user_id=user_id,
        topic_id=topic_id,
        mastery_level=0,
        review_count=0
    )

    return repository.create_progress(
        db,
        progress
    )


def get_progress_by_subject(
    db: Session,
    user_id: UUID,
    subject_id: UUID
):
    return repository.get_progress_by_subject(
        db,
        user_id,
        subject_id
    )


def update_progress(
    db: Session,
    progress: UserTopicProgress,
    data: ProgressUpdate
):
    progress.mastery_level = data.mastery_level

    if data.review_count is not None:
        progress.review_count = data.review_count
    else:
        progress.review_count += 1

    progress.last_review = datetime.utcnow()

    return repository.update_progress(
        db,
        progress
    )