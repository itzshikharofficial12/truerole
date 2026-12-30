"""add catalogue tables

Revision ID: 7c1e2a9d4b10
Revises: 0b2dae0b8f1c
Create Date: 2026-12-30 21:12:21.984535
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "7c1e2a9d4b10"
down_revision = "0b2dae0b8f1c"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "opportunities",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("current_revision_id", sa.BigInteger(), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("close_reason", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('raw', 'normalized', 'validated', 'in_review', 'published',"
            " 'rejected', 'expired')",
            name="ck_opportunities_status",
        ),
        sa.CheckConstraint(
            "(closed_at IS NULL) = (close_reason IS NULL)", name="ck_opportunities_close_reason"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_opportunities_status", "opportunities", ["status"], unique=False)
    op.create_table(
        "raw_records",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("source_key", sa.Text(), nullable=False),
        sa.Column("board", sa.Text(), nullable=True),
        sa.Column("external_id", sa.Text(), nullable=False),
        sa.Column("content_hash", sa.Text(), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("run_id", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "source_key",
            "board",
            "external_id",
            "content_hash",
            name="uq_raw_records_identity_hash",
            postgresql_nulls_not_distinct=True,
        ),
    )
    op.create_index(
        "ix_raw_records_identity",
        "raw_records",
        ["source_key", "board", "external_id"],
        unique=False,
    )
    op.create_table(
        "skills",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("category", sa.Text(), nullable=True),
        sa.CheckConstraint("id = lower(id)", name="ck_skills_id_lowercase"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "opportunity_revisions",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("opportunity_id", sa.Text(), nullable=False),
        sa.Column("raw_record_id", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("type", sa.Text(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("organization", sa.Text(), nullable=True),
        sa.Column("role_family", sa.Text(), nullable=True),
        sa.Column("work_mode", sa.Text(), nullable=True),
        sa.Column(
            "locations", postgresql.ARRAY(sa.Text()), server_default=sa.text("'{}'"), nullable=False
        ),
        sa.Column(
            "skills_required",
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.Column(
            "skills_preferred",
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.Column("grad_years", postgresql.ARRAY(sa.BigInteger()), nullable=True),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("registration_deadline", sa.DateTime(timezone=True), nullable=True),
        sa.Column("apply_url", sa.Text(), nullable=True),
        sa.Column("parser_version", sa.Text(), nullable=False),
        sa.Column("policy_version", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status <> 'published' OR (type IS NOT NULL AND title IS NOT NULL"
            " AND organization IS NOT NULL AND apply_url IS NOT NULL)",
            name="ck_opportunity_revisions_published_complete",
        ),
        sa.CheckConstraint(
            "status IN ('raw', 'normalized', 'validated', 'in_review', 'published',"
            " 'rejected', 'expired')",
            name="ck_opportunity_revisions_status",
        ),
        sa.CheckConstraint(
            "type IN ('full_time', 'part_time', 'internship', 'hackathon', 'competition',"
            " 'fellowship', 'graduate_program')",
            name="ck_opportunity_revisions_type",
        ),
        sa.CheckConstraint(
            "work_mode IN ('onsite', 'remote', 'hybrid')", name="ck_opportunity_revisions_work_mode"
        ),
        sa.ForeignKeyConstraint(["opportunity_id"], ["opportunities.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["raw_record_id"], ["raw_records.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_opportunity_revisions_opportunity_id"),
        "opportunity_revisions",
        ["opportunity_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_opportunity_revisions_raw_record_id"),
        "opportunity_revisions",
        ["raw_record_id"],
        unique=False,
    )
    # opportunities and opportunity_revisions point at each other, so this key comes after both.
    op.create_foreign_key(
        "fk_opportunities_current_revision",
        "opportunities",
        "opportunity_revisions",
        ["current_revision_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_table(
        "opportunity_sources",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("opportunity_id", sa.Text(), nullable=False),
        sa.Column("source_key", sa.Text(), nullable=False),
        sa.Column("board", sa.Text(), nullable=True),
        sa.Column("external_id", sa.Text(), nullable=False),
        sa.Column(
            "first_seen_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "last_seen_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("gone_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["opportunity_id"], ["opportunities.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "source_key",
            "board",
            "external_id",
            name="uq_opportunity_sources_identity",
            postgresql_nulls_not_distinct=True,
        ),
    )
    op.create_index(
        op.f("ix_opportunity_sources_opportunity_id"),
        "opportunity_sources",
        ["opportunity_id"],
        unique=False,
    )
    op.create_table(
        "skill_aliases",
        sa.Column("alias", sa.Text(), nullable=False),
        sa.Column("skill_id", sa.Text(), nullable=False),
        sa.CheckConstraint("alias = lower(alias)", name="ck_skill_aliases_lowercase"),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("alias"),
    )
    op.create_index(op.f("ix_skill_aliases_skill_id"), "skill_aliases", ["skill_id"], unique=False)
    op.create_table(
        "review_items",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("revision_id", sa.BigInteger(), nullable=False),
        sa.Column("reason_codes", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("state", sa.Text(), server_default="open", nullable=False),
        sa.Column("decided_by", sa.Integer(), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "(state = 'open') = (decided_at IS NULL)", name="ck_review_items_decided_at"
        ),
        sa.CheckConstraint(
            "state IN ('open', 'approved', 'rejected')", name="ck_review_items_state"
        ),
        sa.CheckConstraint("cardinality(reason_codes) > 0", name="ck_review_items_has_reason"),
        sa.ForeignKeyConstraint(["decided_by"], ["students.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["revision_id"], ["opportunity_revisions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_review_items_revision_id"), "review_items", ["revision_id"], unique=False
    )
    op.create_index(
        "uq_review_items_one_open",
        "review_items",
        ["revision_id"],
        unique=True,
        postgresql_where=sa.text("state = 'open'"),
    )
    op.create_table(
        "validation_results",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("revision_id", sa.BigInteger(), nullable=False),
        sa.Column("rule", sa.Text(), nullable=False),
        sa.Column("result", sa.Text(), nullable=False),
        sa.Column("reason_code", sa.Text(), nullable=True),
        sa.Column("detail", sa.Text(), nullable=True),
        sa.Column("policy_version", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "result = 'pass' OR reason_code IS NOT NULL", name="ck_validation_results_reason"
        ),
        sa.CheckConstraint(
            "result IN ('pass', 'fail', 'unknown')", name="ck_validation_results_result"
        ),
        sa.ForeignKeyConstraint(["revision_id"], ["opportunity_revisions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_validation_results_revision_id"),
        "validation_results",
        ["revision_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_constraint("fk_opportunities_current_revision", "opportunities", type_="foreignkey")
    op.drop_index(op.f("ix_validation_results_revision_id"), table_name="validation_results")
    op.drop_table("validation_results")
    op.drop_index(
        "uq_review_items_one_open",
        table_name="review_items",
        postgresql_where=sa.text("state = 'open'"),
    )
    op.drop_index(op.f("ix_review_items_revision_id"), table_name="review_items")
    op.drop_table("review_items")
    op.drop_index(op.f("ix_skill_aliases_skill_id"), table_name="skill_aliases")
    op.drop_table("skill_aliases")
    op.drop_index(op.f("ix_opportunity_sources_opportunity_id"), table_name="opportunity_sources")
    op.drop_table("opportunity_sources")
    op.drop_index(
        op.f("ix_opportunity_revisions_raw_record_id"), table_name="opportunity_revisions"
    )
    op.drop_index(
        op.f("ix_opportunity_revisions_opportunity_id"), table_name="opportunity_revisions"
    )
    op.drop_table("opportunity_revisions")
    op.drop_table("skills")
    op.drop_index("ix_raw_records_identity", table_name="raw_records")
    op.drop_table("raw_records")
    op.drop_index("ix_opportunities_status", table_name="opportunities")
    op.drop_table("opportunities")
