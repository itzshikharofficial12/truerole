import pytest
from fastapi.testclient import TestClient

from truerole.api.catalogue import routes
from truerole.config import settings
from truerole.engine.jobs.files import FileSink
from truerole.engine.jobs.preview import load_preview, to_preview
from truerole.engine.schema import RawListing
from truerole.main import app


def raw(source: str, payload: dict, external_id: str = "1") -> RawListing:
    return RawListing(
        source_key=source,
        external_id=external_id,
        url="https://example.com/j",
        fetched_at="2026-12-26T00:00:00Z",
        payload=payload,
    )


def test_unknown_values_stay_none_and_nothing_is_published() -> None:
    item = to_preview(raw("greenhouse", {"title": "Engineer"}), "Acme", "acme")
    assert (item.type, item.work_mode, item.compensation, item.deadline) == (None,) * 4
    assert item.status == "raw"


def test_markup_from_a_board_is_removed() -> None:
    content = "&lt;p&gt;Build &amp;amp; ship&lt;/p&gt;&lt;img src=x onerror=alert(1)&gt;"
    item = to_preview(raw("greenhouse", {"title": "T", "content": content}), "Acme", "acme")
    assert item.description == "Build & ship"


@pytest.mark.parametrize(
    ("title", "stated", "expected"),
    [
        ("Backend Intern", None, "internship"),
        ("Analyst", "Intern", "internship"),
        ("Internal Auditor", None, None),
        ("Engineer", "Full-time Employment", "full_time"),
        ("Engineer", "On-roll", None),
    ],
)
def test_type_comes_only_from_what_is_written(title, stated, expected) -> None:
    payload = {"text": title, "categories": {"commitment": stated}}
    assert to_preview(raw("lever", payload), "Acme", "acme").type == expected


def test_ashby_salary_is_read() -> None:
    part = {
        "compensationType": "Salary",
        "minValue": 10,
        "maxValue": 20,
        "currencyCode": "INR",
        "interval": "1 MONTH",
    }
    payload = {"title": "T", "compensation": {"summaryComponents": [part]}}
    pay = to_preview(raw("ashby", payload), "Acme", "acme").compensation
    assert (pay.min_amount, pay.max_amount, pay.currency, pay.period) == (10, 20, "INR", "month")


def test_routes_filter_and_are_local_only(tmp_path, monkeypatch) -> None:
    from truerole.engine.jobs.companies import load_companies

    company = load_companies()[0]
    sink = FileSink(tmp_path)
    title = {"greenhouse": "title", "ashby": "title", "lever": "text"}[company.source]
    jobs = [raw(company.source, {title: name}, name) for name in ["Engineer", "Intern"]]
    sink(company, jobs, [j.external_id for j in jobs])
    sink.write_summary([])
    monkeypatch.setattr(routes, "load_preview", lambda: load_preview(tmp_path))
    client = TestClient(app)

    body = client.get("/opportunities").json()
    found = body["items"]
    assert body["total"] == 2
    assert [i["title"] for i in found] == ["Intern", "Engineer"]
    assert [i["title"] for i in client.get("/opportunities?role=eng").json()["items"]] == [
        "Engineer"
    ]
    second = client.get("/opportunities?offset=1&limit=1").json()
    assert ([i["title"] for i in second["items"]], second["total"]) == (["Engineer"], 2)
    assert client.get("/opportunities?offset=9").json() == {"items": [], "total": 2}
    assert client.get(f"/opportunities/{found[0]['id']}").status_code == 200
    assert client.get("/opportunities/nope").status_code == 404

    monkeypatch.setattr(settings, "environment", "staging")
    assert client.get("/opportunities").status_code == 404
