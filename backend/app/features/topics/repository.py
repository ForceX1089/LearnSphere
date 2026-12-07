from uuid import UUID

from sqlalchemy.orm import Session

from app.features.topics.model import Topic


def create_topic(
    db: Session,
    topic: Topic
):
    db.add(topic)
    db.commit()
    db.refresh(topic)

    return topic


def get_topics(
    db: Session,
    subject_id: UUID
):
    return (
        db.query(Topic)
        .filter(Topic.subject_id == subject_id)
        .all()
    )


def get_topic(
    db: Session,
    topic_id: UUID,
    subject_id: UUID
):
    return (
        db.query(Topic)
        .filter(
            Topic.id == topic_id,
            Topic.subject_id == subject_id
        )
        .first()
    )


def update_topic(
    db: Session,
    topic: Topic
):
    db.commit()
    db.refresh(topic)

    return topic


def delete_topic(
    db: Session,
    topic: Topic
):
    db.delete(topic)
    db.commit()