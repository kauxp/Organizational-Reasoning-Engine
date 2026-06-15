from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending_v1")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    ai_answers: Mapped[list["AIAnswer"]] = relationship(
        back_populates="question", cascade="all, delete-orphan"
    )
    expert_answer: Mapped["ExpertAnswer | None"] = relationship(
        back_populates="question", uselist=False, cascade="all, delete-orphan"
    )
    learning_event: Mapped["LearningEvent | None"] = relationship(
        back_populates="question", uselist=False, cascade="all, delete-orphan"
    )


class AIAnswer(Base):
    __tablename__ = "ai_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), nullable=False)
    version: Mapped[str] = mapped_column(String(10), nullable=False)
    answer_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    question: Mapped["Question"] = relationship(back_populates="ai_answers")


class ExpertAnswer(Base):
    __tablename__ = "expert_answers"
    __table_args__ = (UniqueConstraint("question_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    question: Mapped["Question"] = relationship(back_populates="expert_answer")


class LearningEvent(Base):
    __tablename__ = "learning_events"
    __table_args__ = (UniqueConstraint("question_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), nullable=False)
    v1_similarity: Mapped[float] = mapped_column(Float, nullable=False)
    v2_similarity: Mapped[float | None] = mapped_column(Float, nullable=True)
    improvement_delta: Mapped[float | None] = mapped_column(Float, nullable=True)
    pattern_json: Mapped[str] = mapped_column(Text, nullable=False)
    gap_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    question: Mapped["Question"] = relationship(back_populates="learning_event")
