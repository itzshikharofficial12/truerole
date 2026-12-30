"""Opportunities, revisions, validation results, review queue, skills taxonomy. Owner: Dev 2.

How the tables fit together:

- `raw_records`: each listing exactly as fetched. A new row only when its content changes, so
  replaying a run adds nothing.
- `opportunity_sources`: links (source, board, external id) to one opportunity. Two sources can
  point at the same opportunity, which is how a merged duplicate keeps its history.
- `opportunity_revisions`: each normalised version, with the columns search and ranking use.
- `opportunities`: the stable id that students and applications use, its status and its
  current revision.
- `validation_results`, `review_items`: every check and every admin decision, with its reason.
- `skills`, `skill_aliases`: the shared skills list.

A value the source did not give stays NULL. Columns holding enum values are text, checked against
the enums in `engine/schema.py`. Every constraint is named so a migration can be undone.
"""

import uuid
from datetime import date, datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from truerole.db import Base
from truerole.engine.schema import OpportunityType, Status, WorkMode

CHECK_RESULTS = ("pass", "fail", "unknown")
REVIEW_STATES = ("open", "approved", "rejected")


def _one_of(column: str, values: type[StrEnum] | tuple[str, ...], name: str) -> CheckConstraint:
    """A CHECK passes on NULL, so nullable columns stay nullable."""
    allowed = ", ".join(f"'{v}'" for v in values)
    return CheckConstraint(f"{column} IN ({allowed})", name=name)


def _text_list() -> Mapped[list[str]]:
    return mapped_column(ARRAY(Text), default=list, server_default=text("'{}'"))


def _now() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now())


def new_opportunity_id() -> str:
    """Stable and never reused. Applications and saves point at it."""
    return f"opp_{uuid.uuid4().hex[:16]}"


class RawRecord(Base):
    """A listing exactly as a source returned it."""

    __tablename__ = "raw_records"
    __table_args__ = (
        # NULL boards count as equal, so a board-less source cannot store the same content twice.
        UniqueConstraint(
            "source_key",
            "board",
            "external_id",
            "content_hash",
            name="uq_raw_records_identity_hash",
            postgresql_nulls_not_distinct=True,
        ),
        Index("ix_raw_records_identity", "source_key", "board", "external_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    source_key: Mapped[str] = mapped_column(Text)
    board: Mapped[str | None] = mapped_column(Text)
    external_id: Mapped[str] = mapped_column(Text)
    content_hash: Mapped[str] = mapped_column(Text)  # sha256 of the payload, keys sorted
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    run_id: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = _now()


class Opportunity(Base):
    """The stable identity of one opportunity. Its content lives in its current revision."""

    __tablename__ = "opportunities"
    __table_args__ = (
        _one_of("status", Status, "ck_opportunities_status"),
        CheckConstraint(
            "(closed_at IS NULL) = (close_reason IS NULL)", name="ck_opportunities_close_reason"
        ),
        Index("ix_opportunities_status", "status"),
    )

    id: Mapped[str] = mapped_column(Text, primary_key=True, default=new_opportunity_id)
    status: Mapped[str] = mapped_column(Text)
    # Set after the revision exists, so this foreign key is added after both tables.
    current_revision_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "opportunity_revisions.id",
            use_alter=True,
            name="fk_opportunities_current_revision",
            ondelete="SET NULL",
        ),
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Availability, kept apart from publication: a closed listing keeps students' history.
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    close_reason: Mapped[str | None] = mapped_column(Text)  # a ReasonCode value
    created_at: Mapped[datetime] = _now()
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class OpportunitySource(Base):
    """Where an opportunity was seen. Expiry for "missing from runs" needs every source to agree."""

    __tablename__ = "opportunity_sources"
    __table_args__ = (
        UniqueConstraint(
            "source_key",
            "board",
            "external_id",
            name="uq_opportunity_sources_identity",
            postgresql_nulls_not_distinct=True,
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    opportunity_id: Mapped[str] = mapped_column(
        ForeignKey("opportunities.id", ondelete="CASCADE"), index=True
    )
    source_key: Mapped[str] = mapped_column(Text)
    board: Mapped[str | None] = mapped_column(Text)
    external_id: Mapped[str] = mapped_column(Text)
    first_seen_at: Mapped[datetime] = _now()
    last_seen_at: Mapped[datetime] = _now()
    # Set only when this source confirmed the listing is gone (two successful runs without it).
    gone_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class OpportunityRevision(Base):
    """One normalised version. Fields may be NULL so a rejected version is still recorded."""

    __tablename__ = "opportunity_revisions"
    __table_args__ = (
        _one_of("status", Status, "ck_opportunity_revisions_status"),
        _one_of("type", OpportunityType, "ck_opportunity_revisions_type"),
        _one_of("work_mode", WorkMode, "ck_opportunity_revisions_work_mode"),
        # Nothing incomplete can ever be shown to students.
        CheckConstraint(
            "status <> 'published' OR (type IS NOT NULL AND title IS NOT NULL"
            " AND organization IS NOT NULL AND apply_url IS NOT NULL)",
            name="ck_opportunity_revisions_published_complete",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    opportunity_id: Mapped[str] = mapped_column(
        ForeignKey("opportunities.id", ondelete="CASCADE"), index=True
    )
    raw_record_id: Mapped[int] = mapped_column(
        ForeignKey("raw_records.id", ondelete="RESTRICT"), index=True
    )
    status: Mapped[str] = mapped_column(Text)
    data: Mapped[dict[str, Any] | None] = mapped_column(JSONB)  # the full normalised Opportunity
    type: Mapped[str | None] = mapped_column(Text)
    title: Mapped[str | None] = mapped_column(Text)
    organization: Mapped[str | None] = mapped_column(Text)
    role_family: Mapped[str | None] = mapped_column(Text)
    work_mode: Mapped[str | None] = mapped_column(Text)
    locations: Mapped[list[str]] = _text_list()
    skills_required: Mapped[list[str]] = _text_list()
    skills_preferred: Mapped[list[str]] = _text_list()
    grad_years: Mapped[list[int] | None] = mapped_column(ARRAY(BigInteger))  # NULL = not stated
    deadline: Mapped[date | None] = mapped_column(Date)
    registration_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    apply_url: Mapped[str | None] = mapped_column(Text)
    parser_version: Mapped[str] = mapped_column(Text)
    policy_version: Mapped[str | None] = mapped_column(Text)  # set when a decision is made
    created_at: Mapped[datetime] = _now()
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ValidationResult(Base):
    """One rule's result for one revision."""

    __tablename__ = "validation_results"
    __table_args__ = (
        _one_of("result", CHECK_RESULTS, "ck_validation_results_result"),
        # Rule 7: anything but a pass carries its reason.
        CheckConstraint(
            "result = 'pass' OR reason_code IS NOT NULL", name="ck_validation_results_reason"
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    revision_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_revisions.id", ondelete="CASCADE"), index=True
    )
    rule: Mapped[str] = mapped_column(Text)
    result: Mapped[str] = mapped_column(Text)
    reason_code: Mapped[str | None] = mapped_column(Text)
    detail: Mapped[str | None] = mapped_column(Text)
    policy_version: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = _now()


class ReviewItem(Base):
    """A revision waiting for, or decided by, an admin."""

    __tablename__ = "review_items"
    __table_args__ = (
        _one_of("state", REVIEW_STATES, "ck_review_items_state"),
        CheckConstraint("cardinality(reason_codes) > 0", name="ck_review_items_has_reason"),
        CheckConstraint(
            "(state = 'open') = (decided_at IS NULL)", name="ck_review_items_decided_at"
        ),
        # At most one open item per revision.
        Index(
            "uq_review_items_one_open",
            "revision_id",
            unique=True,
            postgresql_where=text("state = 'open'"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    revision_id: Mapped[int] = mapped_column(
        ForeignKey("opportunity_revisions.id", ondelete="CASCADE"), index=True
    )
    reason_codes: Mapped[list[str]] = mapped_column(ARRAY(Text))
    state: Mapped[str] = mapped_column(Text, default="open", server_default="open")
    decided_by: Mapped[int | None] = mapped_column(ForeignKey("students.id", ondelete="SET NULL"))
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = _now()


class Skill(Base):
    """One canonical skill, e.g. id "javascript", name "JavaScript"."""

    __tablename__ = "skills"
    __table_args__ = (CheckConstraint("id = lower(id)", name="ck_skills_id_lowercase"),)

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(Text)


class SkillAlias(Base):
    """Another way of writing a skill, e.g. "js" for "javascript". Stored lowercase."""

    __tablename__ = "skill_aliases"
    __table_args__ = (CheckConstraint("alias = lower(alias)", name="ck_skill_aliases_lowercase"),)

    alias: Mapped[str] = mapped_column(Text, primary_key=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"), index=True)
