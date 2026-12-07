from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TopicCreate(BaseModel):
    name: str
    description: str | None = None


class TopicUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class GeneratedTopic(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=255
    )
    description: str | None = None


class GeneratedTopics(BaseModel):
    topics: list[GeneratedTopic]


class TopicGenerationRequest(BaseModel):
    subject_id: UUID


class TopicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    subject_id: UUID

    name: str
    description: str | None

    created_at: datetime
    updated_at: datetime