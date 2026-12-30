"""Checks the catalogue migration without a database, by rendering its SQL.

The rules themselves (unique keys, checks) were also tried by hand on Postgres: see the PR.
"""

import io
import re
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

from truerole.models.catalogue import (
    Opportunity,
    OpportunityRevision,
    OpportunitySource,
    RawRecord,
    ReviewItem,
    Skill,
    SkillAlias,
    ValidationResult,
    new_opportunity_id,
)

BACKEND = Path(__file__).parents[1]
MODELS = [
    RawRecord,
    Opportunity,
    OpportunitySource,
    OpportunityRevision,
    ValidationResult,
    ReviewItem,
    Skill,
    SkillAlias,
]


def sql(run, revision: str) -> str:
    out = io.StringIO()
    config = Config(BACKEND / "alembic.ini", output_buffer=out)
    config.set_main_option("script_location", str(BACKEND / "migrations"))
    run(config, revision, sql=True)
    return out.getvalue()


@pytest.mark.parametrize("model", MODELS, ids=lambda m: m.__tablename__)
def test_migration_has_every_column_rule_and_index_of_the_model(model) -> None:
    table = model.__table__
    script = sql(command.upgrade, "head")
    created = script.split(f"CREATE TABLE {table.name} (")[1].split(";")[0]
    columns = {line.split()[0] for line in created.splitlines() if line.strip(" )")}
    assert {column.name for column in table.columns} <= columns
    for rule in table.constraints:
        if rule.name and not rule.name.startswith("fk_"):
            assert rule.name in created
    for index in table.indexes:
        assert re.search(rf"CREATE (UNIQUE )?INDEX {index.name} ON {table.name}", script)


def test_circular_key_is_added_after_both_tables() -> None:
    script = sql(command.upgrade, "head")
    fk = script.index("ADD CONSTRAINT fk_opportunities_current_revision")
    assert fk > script.index("CREATE TABLE opportunity_revisions (")


def test_only_complete_revisions_can_be_published() -> None:
    assert "ck_opportunity_revisions_published_complete" in sql(command.upgrade, "head")


def test_migration_can_be_undone() -> None:
    undone = sql(command.downgrade, "7c1e2a9d4b10:0b2dae0b8f1c")
    assert undone.index("DROP CONSTRAINT fk_opportunities_current_revision") < undone.index(
        "DROP TABLE opportunity_revisions"
    )
    assert undone.index("DROP TABLE opportunity_revisions") < undone.index(
        "DROP TABLE opportunities"
    )
    assert "DROP TABLE students" not in undone


def test_opportunity_ids_are_prefixed_and_unique() -> None:
    ids = {new_opportunity_id() for _ in range(1000)}
    assert len(ids) == 1000
    assert all(re.fullmatch(r"opp_[0-9a-f]{16}", i) for i in ids)
