import json

import pytest
from pydantic import ValidationError

from truerole.engine.collectors.base import Collector, FetchError
from truerole.engine.jobs import __main__ as cli
from truerole.engine.jobs.companies import Company, load_companies
from truerole.engine.jobs.files import FileSink
from truerole.engine.jobs.runner import COLLECTORS, run
from truerole.engine.schema import RawListing


class FakeCollector(Collector):
    """Behaves according to the board name, without any network."""

    source_key = "fake"

    def fetch(self, board: str) -> list[RawListing]:
        if board == "down":
            raise FetchError("HTTP 500")
        if board == "bug":
            raise KeyError("oops")
        if board == "empty":
            return []
        return [
            RawListing(
                source_key="fake",
                external_id="1",
                url="https://example.com/1",
                fetched_at="2026-12-26T00:00:00Z",
                payload={"id": 1},
            )
        ]


def company(board: str, source: str = "fake") -> Company:
    return Company(name=board.title(), source=source, board=board)


def test_company_list_is_valid_and_every_source_has_a_collector() -> None:
    companies = load_companies()
    assert companies
    assert {c.source for c in companies} <= set(COLLECTORS)


def test_failures_are_recorded_and_do_not_stop_the_run(tmp_path) -> None:
    sink = FileSink(tmp_path)
    boards = [company("down"), company("bug"), company("x", "nope"), company("good")]
    results = run(boards, {"fake": FakeCollector()}, sink)
    sink.write_summary(results)

    assert [(r.ok, r.count) for r in results] == [(False, None)] * 3 + [(True, 1)]
    assert all(r.error for r in results[:3])
    assert sorted(p.name for p in sink.folder.iterdir()) == [
        "fake-good.ids.json",
        "fake-good.json",
        "summary.json",
    ]
    assert len(json.loads((sink.folder / "summary.json").read_text())) == 4


def test_empty_board_writes_an_empty_file(tmp_path) -> None:
    sink = FileSink(tmp_path)
    [result] = run([company("empty")], {"fake": FakeCollector()}, sink)
    assert (result.ok, result.count) == (True, 0)
    assert json.loads((sink.folder / "fake-empty.json").read_text()) == []
    assert (tmp_path / ".gitignore").read_text() == "*\n"


def test_a_failed_save_is_a_failed_run() -> None:
    def full_disk(*_: object) -> None:
        raise OSError("disk full")

    [result] = run([company("good")], {"fake": FakeCollector()}, full_disk)
    assert (result.ok, result.count) == (False, None)


@pytest.mark.parametrize("board", ["../up", "a/b", "", "ok\n"])
def test_company_list_rejects_unsafe_boards(board) -> None:
    with pytest.raises(ValidationError):
        Company(name="X", source="fake", board=board)


def test_company_list_rejects_duplicates(tmp_path) -> None:
    path = tmp_path / "c.json"
    path.write_text(json.dumps([company("a").model_dump()] * 2))
    with pytest.raises(ValueError, match="duplicate"):
        load_companies(path)


def test_command_exits_non_zero_when_a_board_fails(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(cli, "load_companies", lambda: [company("good"), company("down")])
    monkeypatch.setattr(cli, "COLLECTORS", {"fake": FakeCollector})
    assert cli.main(["--out", str(tmp_path)]) == 1
    assert cli.main(["--out", str(tmp_path), "--board", "good"]) == 0
