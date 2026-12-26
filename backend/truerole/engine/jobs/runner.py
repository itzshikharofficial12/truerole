"""One collection run over the company list. Owner: Dev 1."""

import logging
from collections.abc import Callable, Mapping
from datetime import datetime

from pydantic import BaseModel

from truerole.engine.collectors.ashby import AshbyCollector
from truerole.engine.collectors.base import Collector, FetchError
from truerole.engine.collectors.greenhouse import GreenhouseCollector
from truerole.engine.collectors.lever import LeverCollector
from truerole.engine.jobs.companies import Company
from truerole.engine.jobs.location import is_outside_india
from truerole.engine.schema import RawListing

logger = logging.getLogger(__name__)

# New sources, including hackathon ones, are added here.
COLLECTORS: dict[str, type[Collector]] = {
    c.source_key: c for c in (GreenhouseCollector, LeverCollector, AshbyCollector)
}

# Where listings go: the ones kept, plus the id of every listing the board returned, so a listing
# that was filtered out is never mistaken for a closed one. Pipeline ingest replaces this later.
Sink = Callable[[Company, list[RawListing], list[str]], None]


class Result(BaseModel):
    company: str
    source: str
    board: str
    ok: bool
    count: int | None = None  # returned by the board; None when the run failed, not zero
    kept: int | None = None  # left after dropping those clearly outside India
    error: str | None = None
    finished_at: datetime


def run(companies: list[Company], collectors: Mapping[str, Collector], sink: Sink) -> list[Result]:
    """Collect every company. A failure is recorded and never stops the others."""
    results = []
    for company in companies:
        count = kept = error = None
        try:
            collector = collectors.get(company.source)
            if collector is None:
                raise FetchError(f"no collector for source {company.source!r}")
            listings = collector.fetch(company.board)
            wanted = [j for j in listings if not is_outside_india(j.source_key, j.payload)]
            sink(company, wanted, [j.external_id for j in listings])
            count, kept = len(listings), len(wanted)
        except FetchError as failure:
            error = str(failure)
        except Exception as failure:  # a bug in one collector must not lose the whole run
            logger.exception("unexpected error collecting %s", company.name)
            error = f"{type(failure).__name__}: {failure}"
        result = Result(
            company=company.name,
            source=company.source,
            board=company.board,
            ok=error is None,
            count=count,
            kept=kept,
            error=error,
            finished_at=datetime.now().astimezone(),
        )
        if result.ok:
            logger.info("ok     %s: kept %d of %d", company.name, kept, count)
        else:
            logger.warning("failed %s: %s", company.name, error)
        results.append(result)
    return results
