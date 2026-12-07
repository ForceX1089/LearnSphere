from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class SubjectCreate(BaseModel):
    name: str
    description: str | None = None
    color: str | None = None
    icon: str | None = None
    semester: str | None = None


class SubjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    color: str | None = None
    icon: str | None = None
    semester: str | None = None
    archived: bool | None = None


class SubjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID

    name: str
    description: str | None
    color: str | None
    icon: str | None
    semester: str | None

    archived: bool

    created_at: datetime
    updated_at: datetime