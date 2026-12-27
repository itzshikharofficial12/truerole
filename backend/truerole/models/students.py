"""Students, profiles and preferences, saves, applications, status history, notes. Owner: Dev 3."""

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Text, false, func, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from truerole.db import Base


class Student(Base):
    """One account."""

    __tablename__ = "students"
    # One person must not get two accounts through different capitals.
    __table_args__ = (CheckConstraint("email = lower(email)", name="ck_students_email_lowercase"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(Text, unique=True)
    # Google's permanent id for the person. An email can be given to someone else later.
    google_sub: Mapped[str | None] = mapped_column(Text, unique=True)
    # Changed only by hand in the database. No route may set it.
    is_admin: Mapped[bool] = mapped_column(default=False, server_default=false())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class StudentSession(Base):
    """A signed-in browser. Only a hash is kept, so a leaked table cannot be used to sign in."""

    __tablename__ = "student_sessions"

    token_hash: Mapped[str] = mapped_column(Text, primary_key=True)
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), index=True
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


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
