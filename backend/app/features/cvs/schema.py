from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CVResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str

    file_name: str | None = None
    file_extension: str | None = None
    file_size: int | None = None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

class CVResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str

    file_name: str | None = None
    file_extension: str | None = None
    file_size: int | None = None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class CVAnalysis(BaseModel):
    profile_summary: str

    skills: list[str]
    education: list[str]
    experience: list[str]
    projects: list[str]

    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]


class InterviewRequest(BaseModel):
    job_title: str
    number_of_questions: int = Field(
        default=5,
        ge=1,
        le=20
    )


class InterviewQuestion(BaseModel):
    question: str
    reason: str


class CVSuggestion(BaseModel):
    section: str
    current: str
    suggestion: str
    reason: str


class InterviewAnalysis(BaseModel):
    job_title: str
    interview_questions: list[InterviewQuestion]
    cv_suggestions: list[CVSuggestion]