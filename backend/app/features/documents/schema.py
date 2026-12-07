from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    subject_id: UUID

    title: str
    description: str | None

    file_name: str
    file_extension: str

    file_size: int

    page_count: int | None

    document_type: str
    processed: bool

    created_at: datetime
    updated_at: datetime