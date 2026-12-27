"""add sign in

Revision ID: 0b2dae0b8f1c
Revises: 5d4373aa5d49
Create Date: 2026-12-27 15:29:14.976172
"""

import sqlalchemy as sa
from alembic import op

revision = "0b2dae0b8f1c"
down_revision = "5d4373aa5d49"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "student_sessions",
        sa.Column("token_hash", sa.Text(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("token_hash"),
    )
    op.create_index(
        op.f("ix_student_sessions_student_id"), "student_sessions", ["student_id"], unique=False
    )
    op.add_column("students", sa.Column("google_sub", sa.Text(), nullable=True))
    op.add_column(
        "students",
        sa.Column("is_admin", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )
    op.create_unique_constraint("students_google_sub_key", "students", ["google_sub"])


def downgrade() -> None:
    op.drop_constraint("students_google_sub_key", "students", type_="unique")
    op.drop_column("students", "is_admin")
    op.drop_column("students", "google_sub")
    op.drop_index(op.f("ix_student_sessions_student_id"), table_name="student_sessions")
    op.drop_table("student_sessions")
