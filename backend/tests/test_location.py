import pytest

from truerole.engine.collectors.base import Collector
from truerole.engine.jobs.companies import Company
from truerole.engine.jobs.location import is_outside_india
from truerole.engine.jobs.runner import run
from truerole.engine.schema import RawListing


def greenhouse(location: str | None, *offices: str) -> dict:
    return {"location": {"name": location}, "offices": [{"name": o} for o in offices]}


@pytest.mark.parametrize(
    "location",
    [
        "San Francisco",
        "Remote - US",
        "Remote, Germany",
        "London, UK",
        "US / Canada",
        "Poland OR Romania OR Dublin",
        "Remote - North America",
        "Remote - NAMER",
        "San Francisco, CA • New York, NY • United States",
        "Indianapolis, Indiana",
    ],
)
def test_clearly_outside_india_is_dropped(location) -> None:
    assert is_outside_india("greenhouse", greenhouse(location))


@pytest.mark.parametrize(
    "location",
    [
        None,
        "",
        "Remote",
        "Hybrid",
        "Distributed",
        "APAC",
        "Worldwide",
        "EMEA",
        "Chicago, Remote",
        "London or Remote",
        "Springfield",
        "Join us",
        "Bangalore",
        "Aligarh, Uttar Pradesh",
        "Mohali, IND",
        "San Francisco; Bengaluru",
        "Remote - US; Springfield",
        "Remote - CA; Remote - Chicago",
        "Vellore, TN",
    ],
)
def test_india_or_unclear_is_kept(location) -> None:
    assert not is_outside_india("greenhouse", greenhouse(location))


def test_greenhouse_offices_count() -> None:
    assert is_outside_india("greenhouse", greenhouse("Hybrid", "London"))
    assert not is_outside_india("greenhouse", greenhouse("London", "Pune"))


def test_greenhouse_office_name_and_address_are_one_place() -> None:
    job = greenhouse("New York")
    job["offices"] = [{"name": "Pittsburgh", "location": "Pittsburgh, Pennsylvania"}]
    assert is_outside_india("greenhouse", job)


def test_lever_and_ashby_fields() -> None:
    london = {"categories": {"location": "London"}}
    assert is_outside_india("lever", london)
    assert not is_outside_india("lever", london | {"country": "IN"})
    tokyo = {"location": "Tokyo", "address": {"postalAddress": {"addressCountry": "Japan"}}}
    assert is_outside_india("ashby", tokyo)
    assert not is_outside_india("ashby", tokyo | {"secondaryLocations": [{"location": "Delhi"}]})


def test_unknown_source_is_never_filtered() -> None:
    assert not is_outside_india("devpost", {"location": "London"})


def test_runner_reports_ids_of_dropped_listings() -> None:
    class Board(Collector):
        source_key = "greenhouse"

        def fetch(self, board: str) -> list[RawListing]:
            return [
                RawListing(
                    source_key="greenhouse",
                    external_id=str(i),
                    url="https://example.com/j",
                    fetched_at="2026-12-26T00:00:00Z",
                    payload=greenhouse(place),
                )
                for i, place in enumerate(["London", "Pune"])
            ]

    saved = []
    company = Company(name="X", source="greenhouse", board="x")
    [result] = run([company], {"greenhouse": Board()}, lambda *args: saved.append(args))
    [(_, kept, seen)] = saved
    assert (result.count, result.kept) == (2, 1)
    assert [j.external_id for j in kept] == ["1"]
    assert seen == ["0", "1"]
