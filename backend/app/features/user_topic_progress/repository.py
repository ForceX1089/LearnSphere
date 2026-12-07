from uuid import UUID

from sqlalchemy.orm import Session

from app.features.user_topic_progress.model import UserTopicProgress
from app.features.topics.model import Topic


def get_progress(
    db: Session,
    user_id: UUID,
    topic_id: UUID
):
    return (
        db.query(UserTopicProgress)
        .filter(
            UserTopicProgress.user_id == user_id,
            UserTopicProgress.topic_id == topic_id
        )
        .first()
    )


def get_progress_by_subject(
    db: Session,
    user_id: UUID,
    subject_id: UUID
):
    return (
        db.query(UserTopicProgress)
        .join(Topic, Topic.id == UserTopicProgress.topic_id)
        .filter(
            UserTopicProgress.user_id == user_id,
            Topic.subject_id == subject_id
        )
        .all()
    )


def create_progress(
    db: Session,
    progress: UserTopicProgress
):
    db.add(progress)
    db.commit()
    db.refresh(progress)

    return progress


def update_progress(
    db: Session,
    progress: UserTopicProgress
):
    db.commit()
    db.refresh(progress)

    return progress