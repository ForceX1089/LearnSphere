from uuid import UUID

from pydantic import BaseModel,Field,model_validator


class AIQuestion(BaseModel):
    question: str

    subject_id: UUID | None = None

    document_id: UUID | None = None

    n_results: int = 5


class GeneratedQuestion(BaseModel):
    question: str

    answer_a: str
    answer_b: str
    answer_c: str
    answer_d: str

    correct_answer: str = Field(
        pattern="^[ABCD]$"
    )

    explanation: str


class GeneratedQuiz(BaseModel):
    questions: list[GeneratedQuestion]

class QuizGenerationRequest(BaseModel):
    subject_id: UUID | None = None
    document_id: UUID | None = None

    number_of_questions: int = Field(
        default=5,
        ge=1,
        le=20
    )


class TopicQuizGenerationRequest(BaseModel):
    topic_id: UUID

    number_of_questions: int = Field(
        default=5,
        ge=1,
        le=20
    )




class SummaryRequest(BaseModel):
    document_id: UUID | None = None
    subject_id: UUID | None = None

    @model_validator(mode="after")
    def validate_target(self):
        if self.document_id is None and self.subject_id is None:
            raise ValueError(
                "A document or a subject must be specified"
            )

        if (
            self.document_id is not None
            and self.subject_id is not None
        ):
            raise ValueError(
                "Specify either a document or a subject, not both"
            )

        return self