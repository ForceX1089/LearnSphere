from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProgressUpdate(BaseModel):
    mastery_level: int = Field(
        ge=0,
        le=100
    )

    review_count: int | None = Field(
        default=None,
        ge=0
    )


class ProgressResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID

    user_id: UUID
    topic_id: UUID

    mastery_level: int
    review_count: int

    last_review: datetime | None

    created_at: datetime
    updated_at: datetime