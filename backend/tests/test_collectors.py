import json
from collections.abc import Callable
from pathlib import Path

import httpx
import pytest

from truerole.engine.collectors.ashby import AshbyCollector
from truerole.engine.collectors.base import FetchError
from truerole.engine.collectors.greenhouse import GreenhouseCollector
from truerole.engine.collectors.http import MAX_ATTEMPTS, JobBoardCollector
from truerole.engine.collectors.lever import PAGE_SIZE, LeverCollector

FIXTURES = Path(__file__).parent / "fixtures"
ALL = [GreenhouseCollector, LeverCollector, AshbyCollector]
Handler = Callable[[httpx.Request], httpx.Response]


def fixture(name: str) -> object:
    return json.loads((FIXTURES / f"{name}.json").read_text())


def make(cls: type[JobBoardCollector], handler: Handler) -> JobBoardCollector:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return cls(client=client, sleep=lambda _: None)


def replying(cls: type[JobBoardCollector], status: int = 200, **kwargs) -> JobBoardCollector:
    return make(cls, lambda _: httpx.Response(status, **kwargs))


@pytest.mark.parametrize(
    ("cls", "name", "external_id"),
    [
        (GreenhouseCollector, "greenhouse", "101"),
        (LeverCollector, "lever", "a1b2"),
        (AshbyCollector, "ashby", "u1"),
    ],
)
def test_returns_listings_with_untouched_payload(cls, name, external_id) -> None:
    [listing] = replying(cls, json=fixture(name)).fetch("acme")
    data = fixture(name)
    first = data[0] if isinstance(data, list) else data["jobs"][0]
    assert (listing.source_key, listing.external_id) == (name, external_id)
    assert listing.payload == first


@pytest.mark.parametrize(
    ("cls", "empty"),
    [
        (GreenhouseCollector, {"jobs": [], "meta": {"total": 0}}),
        (LeverCollector, []),
        (AshbyCollector, {"jobs": []}),
    ],
)
def test_empty_board_is_a_success(cls, empty) -> None:
    assert replying(cls, json=empty).fetch("acme") == []


@pytest.mark.parametrize("cls", ALL)
@pytest.mark.parametrize(
    "reply",
    [
        {"status": 404},
        {"content": b"<html>"},
        {"json": {"error": "nope"}},
        {"json": None},
    ],
    ids=["not-found", "not-json", "wrong-shape", "null"],
)
def test_bad_response_raises(cls, reply) -> None:
    with pytest.raises(FetchError):
        replying(cls, **reply).fetch("acme")


@pytest.mark.parametrize(
    "job",
    [{"title": "no id"}, {"id": "1"}, {"id": "1", "hostedUrl": "not a url"}, "text"],
)
def test_one_bad_job_fails_the_board(job) -> None:
    good = {"id": "0", "hostedUrl": "https://jobs.lever.co/acme/0"}
    with pytest.raises(FetchError):
        replying(LeverCollector, json=[good, job]).fetch("acme")


def test_greenhouse_rejects_a_short_result() -> None:
    body = fixture("greenhouse") | {"meta": {"total": 2}}
    with pytest.raises(FetchError):
        replying(GreenhouseCollector, json=body).fetch("acme")


def lever_pages(failing_page: int | None = None) -> Handler:
    def handler(request: httpx.Request) -> httpx.Response:
        skip = int(request.url.params["skip"])
        if failing_page is not None and skip == failing_page * PAGE_SIZE:
            return httpx.Response(500)
        count = PAGE_SIZE if skip == 0 else 1
        jobs = [
            {"id": f"{skip + i}", "hostedUrl": f"https://jobs.lever.co/acme/{skip + i}"}
            for i in range(count)
        ]
        return httpx.Response(200, json=jobs)

    return handler


def test_lever_reads_every_page() -> None:
    assert len(make(LeverCollector, lever_pages()).fetch("acme")) == PAGE_SIZE + 1


def test_lever_failed_page_raises_instead_of_returning_part() -> None:
    with pytest.raises(FetchError):
        make(LeverCollector, lever_pages(failing_page=1)).fetch("acme")


@pytest.mark.parametrize(
    ("status", "attempts"), [(429, MAX_ATTEMPTS), (503, MAX_ATTEMPTS), (404, 1), (403, 1)]
)
def test_retries_only_temporary_failures(status, attempts) -> None:
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(status)

    with pytest.raises(FetchError):
        make(AshbyCollector, handler).fetch("acme")
    assert len(calls) == attempts


def test_recovers_after_a_timeout() -> None:
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if len(calls) == 1:
            raise httpx.ReadTimeout("slow", request=request)
        return httpx.Response(200, json=fixture("ashby"))

    assert len(make(AshbyCollector, handler).fetch("acme")) == 1


@pytest.mark.parametrize("cls", ALL)
@pytest.mark.parametrize("board", ["", "..", "a/b", "a?x=1", "acme\n", "@evil.test"])
def test_unsafe_board_name_never_reaches_the_network(cls, board) -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        raise AssertionError("request sent")

    with pytest.raises(FetchError):
        make(cls, handler).fetch(board)


def test_ashby_asks_for_pay() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["includeCompensation"] == "true"
        return httpx.Response(200, json={"jobs": []})

    assert make(AshbyCollector, handler).fetch("acme") == []
