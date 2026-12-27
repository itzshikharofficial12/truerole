"""Checks the migration without a database, by rendering its SQL."""

import io
import re
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

from truerole.models.students import Profile, Student, StudentSession

BACKEND = Path(__file__).parents[1]


def sql(run, revision: str) -> str:
    out = io.StringIO()
    config = Config(BACKEND / "alembic.ini", output_buffer=out)
    config.set_main_option("script_location", str(BACKEND / "migrations"))
    run(config, revision, sql=True)
    return out.getvalue()


@pytest.mark.parametrize("model", [Student, Profile, StudentSession])
def test_migration_has_every_column_and_rule_of_the_model(model) -> None:
    table = model.__table__
    script = sql(command.upgrade, "head")
    created = script.split(f"CREATE TABLE {table.name} (")[1].split(";")[0]
    columns = {line.split()[0] for line in created.splitlines() if line.strip(" )")}
    columns |= set(re.findall(rf"ALTER TABLE {table.name} ADD COLUMN (\w+)", script))
    assert {column.name for column in table.columns} <= columns
    for rule in table.constraints:
        if rule.name:
            assert rule.name in created


def test_deleting_a_student_deletes_the_profile() -> None:
    assert "REFERENCES students (id) ON DELETE CASCADE" in sql(command.upgrade, "head")


def test_migration_can_be_undone() -> None:
    undone = sql(command.downgrade, "0b2dae0b8f1c:base")
    assert undone.index("DROP TABLE profiles") < undone.index("DROP TABLE students")
