import uuid

from sqlalchemy import (
    CHAR,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.database.base import Base


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    subject_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False
    )

    topic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("topics.id", ondelete="SET NULL"),
        nullable=True
    )

    title = Column(
        String(255),
        nullable=False
    )

    difficulty = Column(
        String(30)
    )

    score = Column(
        Integer
    )

    created_at = Column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    quiz_id = Column(
        UUID(as_uuid=True),
        ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False
    )

    question = Column(
        Text,
        nullable=False
    )

    answer_a = Column(
        Text,
        nullable=False
    )

    answer_b = Column(
        Text,
        nullable=False
    )

    answer_c = Column(
        Text,
        nullable=False
    )

    answer_d = Column(
        Text,
        nullable=False
    )

    correct_answer = Column(
        CHAR(1),
        nullable=False
    )

    explanation = Column(
        Text
    )