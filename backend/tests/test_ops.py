from fastapi.testclient import TestClient

from truerole.api.ops import routes
from truerole.config import settings
from truerole.engine.jobs.companies import load_companies
from truerole.engine.jobs.files import FileSink
from truerole.engine.jobs.history import latest_results
from truerole.engine.jobs.runner import Result
from truerole.main import app


def save_run(root, count: int | None) -> None:
    company = load_companies()[0]
    result = Result(
        company=company.name,
        source=company.source,
        board=company.board,
        ok=count is not None,
        count=count,
        finished_at="2026-12-26T00:00:00Z",
    )
    FileSink(root).write_summary([result])


def test_newest_result_wins_even_when_it_failed(tmp_path) -> None:
    save_run(tmp_path, 5)
    save_run(tmp_path, None)
    [result] = latest_results(tmp_path)
    assert (result.ok, result.count) == (False, None)


def test_ops_routes_are_local_only(monkeypatch) -> None:
    monkeypatch.setattr(routes, "latest_results", lambda: [])
    client = TestClient(app)
    assert client.get("/ops/sources").json() == []
    monkeypatch.setattr(settings, "environment", "staging")
    assert client.get("/ops/sources").status_code == 404
    assert client.get("/ops/dashboards/collection").status_code == 404
