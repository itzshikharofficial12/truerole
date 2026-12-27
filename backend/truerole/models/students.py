"""Students, profiles and preferences, saves, applications, status history, notes. Owner: Dev 3."""

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Text, func, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from truerole.db import Base


class Student(Base):
    """One account. How a student signs in is added with the sign-in work."""

    __tablename__ = "students"
    # One person must not get two accounts through different capitals.
    __table_args__ = (CheckConstraint("email = lower(email)", name="ck_students_email_lowercase"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(Text, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


def _text_list() -> Mapped[list[str]]:
    """Empty means the student has not said, the same as null in the other columns."""
    return mapped_column(ARRAY(Text), default=list, server_default=text("'{}'"))


class Profile(Base):
    """What a student told us. Anything unanswered stays unknown and is never filled in."""

    __tablename__ = "profiles"
    __table_args__ = (
        CheckConstraint("grad_year BETWEEN 2000 AND 2100", name="ck_profiles_grad_year"),
        CheckConstraint("min_stipend >= 0", name="ck_profiles_min_stipend"),
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), primary_key=True
    )
    grad_year: Mapped[int | None]
    degree: Mapped[str | None] = mapped_column(Text)
    branch: Mapped[str | None] = mapped_column(Text)
    looking_for: Mapped[list[str]] = _text_list()  # OpportunityType values
    roles: Mapped[list[str]] = _text_list()
    skills_have: Mapped[list[str]] = _text_list()
    skills_want: Mapped[list[str]] = _text_list()
    locations: Mapped[list[str]] = _text_list()
    open_to_remote: Mapped[bool | None]
    min_stipend: Mapped[int | None]  # INR per month
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
