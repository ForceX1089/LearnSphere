from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.features.topics import service
from app.features.topics.schema import (
    TopicCreate,
    TopicGenerationRequest,
    TopicResponse,
    TopicUpdate
)


router = APIRouter(
    prefix="/topics",
    tags=["Topics"]
)


@router.post(
    "/generate",
    response_model=list[TopicResponse]
)
def generate_topics(
    data: TopicGenerationRequest,
    db: Session = Depends(get_db)
):
    try:
        return service.create_ai_topics(
            db=db,
            subject_id=data.subject_id,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post(
    "",
    response_model=TopicResponse
)
def create_topic(
    subject_id: UUID,
    data: TopicCreate,
    db: Session = Depends(get_db)
):
    return service.create_topic(
        db,
        subject_id,
        data
    )


@router.get(
    "/subject/{subject_id}",
    response_model=list[TopicResponse]
)
def get_topics(
    subject_id: UUID,
    db: Session = Depends(get_db)
):
    return service.get_topics(
        db,
        subject_id
    )


@router.get(
    "/{topic_id}",
    response_model=TopicResponse
)
def get_topic(
    topic_id: UUID,
    subject_id: UUID,
    db: Session = Depends(get_db)
):
    topic = service.get_topic(
        db,
        topic_id,
        subject_id
    )

    if not topic:
        raise HTTPException(
            status_code=404,
            detail="Topic not found"
        )

    return topic


@router.put(
    "/{topic_id}",
    response_model=TopicResponse
)
def update_topic(
    topic_id: UUID,
    subject_id: UUID,
    data: TopicUpdate,
    db: Session = Depends(get_db)
):
    topic = service.get_topic(
        db,
        topic_id,
        subject_id
    )

    if not topic:
        raise HTTPException(
            status_code=404,
            detail="Topic not found"
        )

    return service.update_topic(
        db,
        topic,
        data
    )


@router.delete(
    "/{topic_id}"
)
def delete_topic(
    topic_id: UUID,
    subject_id: UUID,
    db: Session = Depends(get_db)
):
    topic = service.get_topic(
        db,
        topic_id,
        subject_id
    )

    if not topic:
        raise HTTPException(
            status_code=404,
            detail="Topic not found"
        )

    service.delete_topic(
        db,
        topic
    )

    return {
        "message": "Topic deleted successfully"
    }