"""What the last collection runs did, per board. Owner: Dev 1."""

from pathlib import Path

from pydantic import TypeAdapter

from truerole.engine.jobs.companies import load_companies
from truerole.engine.jobs.preview import RUNS_DIR
from truerole.engine.jobs.runner import Result

_RESULTS = TypeAdapter(list[Result])


def latest_results(root: Path = RUNS_DIR) -> list[Result]:
    """Each listed board's newest result. Boards that never ran are left out."""
    newest: dict[tuple[str, str], Result] = {}
    for summary in sorted(root.glob("*/summary.json"), reverse=True):
        for result in _RESULTS.validate_json(summary.read_bytes()):
            newest.setdefault((result.source, result.board), result)
    return [newest[key] for c in load_companies() if (key := (c.source, c.board)) in newest]
