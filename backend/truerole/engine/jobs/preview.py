"""Collected listings in a shape the web app can show, before the pipeline exists. Owner: Dev 1.

A temporary preview, read from the local run files. Nothing here is validated or de-duplicated, so
every item has status "raw". Dev 2's catalogue replaces it. A value the board did not give stays
None.
"""

import html
import re
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import BaseModel, HttpUrl, TypeAdapter, ValidationError

from truerole.engine.jobs.companies import load_companies
from truerole.engine.jobs.description import structured_text
from truerole.engine.jobs.location import _places, mentions_india
from truerole.engine.schema import Compensation, OpportunityType, RawListing, Status, WorkMode

RUNS_DIR = Path(__file__).parents[3] / "data" / "collected"
_LISTINGS = TypeAdapter(list[RawListing])


class PreviewListing(BaseModel):
    """The fields of `Opportunity` the web app reads, except that `type` may be unknown."""

    id: str
    type: OpportunityType | None = None
    title: str
    organization: str
    description: str | None = None
    skills_required: list[str] = []
    locations: list[str] = []
    work_mode: WorkMode | None = None
    compensation: Compensation | None = None
    grad_years: list[int] | None = None
    deadline: date | None = None
    event: None = None
    apply_url: HttpUrl
    source_key: str
    status: Status = Status.RAW


def _description(source: str, job: dict) -> str | None:
    if source == "greenhouse":  # sent as escaped HTML
        markup = html.unescape(job.get("content") or "")
    elif source == "lever":  # requirements are in separate lists
        lists = [
            f"<h3>{part.get('text') or ''}</h3><ul>{part.get('content') or ''}</ul>"
            for part in job.get("lists") or []
        ]
        markup = "".join([job.get("description") or "", *lists, job.get("additional") or ""])
    else:
        markup = job.get("descriptionHtml") or ""
    return structured_text(markup) or None


def _kind(title: str, stated: str | None) -> OpportunityType | None:
    """Only from what the company wrote: its employment type, or "intern" in the title."""
    words = re.sub(r"[^a-z]", "", (stated or "").lower())
    if re.search(r"\bintern(ship)?\b", title, re.IGNORECASE) or words.startswith("intern"):
        if not words.startswith("internal"):
            return OpportunityType.INTERNSHIP
    if words.startswith("fulltime"):
        return OpportunityType.FULL_TIME
    if words.startswith("parttime"):
        return OpportunityType.PART_TIME
    return None


def _work_mode(value: Any) -> WorkMode | None:
    word = re.sub(r"[^a-z]", "", str(value or "").lower())
    return WorkMode(word) if word in set(WorkMode) else None


def _period(interval: Any) -> str | None:
    text = str(interval or "").lower()
    return next((unit for unit in ("year", "month", "hour") if unit in text), None)


def _pay(source: str, job: dict) -> Compensation | None:
    if source == "lever" and (pay := job.get("salaryRange")):
        low, high, currency = pay.get("min"), pay.get("max"), pay.get("currency")
        period = _period(pay.get("interval"))
    elif source == "ashby":
        parts = (job.get("compensation") or {}).get("summaryComponents") or []
        pay = next((p for p in parts if p.get("compensationType") == "Salary"), None)
        if pay is None:
            return None
        low, high, currency = pay.get("minValue"), pay.get("maxValue"), pay.get("currencyCode")
        period = _period(pay.get("interval"))
    else:
        return None
    if low is None and high is None:
        return None
    return Compensation(min_amount=low, max_amount=high, currency=currency, period=period)


def _deadline(value: Any) -> date | None:
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def to_preview(listing: RawListing, organization: str, board: str) -> PreviewListing | None:
    """None when the job has no title, since there is nothing honest to show."""
    job, source = listing.payload, listing.source_key
    title = str(job.get("text" if source == "lever" else "title") or "").strip()
    if not title:
        return None
    categories = job.get("categories") or {}
    stated = categories.get("commitment") or job.get("employmentType")
    places = [p.strip() for p in _places(source, job) if isinstance(p, str) and p.strip()]
    if source == "greenhouse":
        # Offices repeat and pad the job's own location, so they are only a fallback.
        own = str((job.get("location") or {}).get("name") or "").strip()
        places = [own] if own else places
    elif source == "ashby":
        others = job.get("secondaryLocations") or []
        places = [p["location"] for p in [job, *others] if p.get("location")]
    elif source == "lever":
        places = categories.get("allLocations") or [categories.get("location")]
        places = [p for p in places if p]
    apply_url = job.get("applyUrl") or str(listing.url)
    try:
        return PreviewListing(
            id=f"{source}-{board}-{listing.external_id}",
            type=_kind(title, stated),
            title=title,
            organization=organization,
            description=_description(source, job),
            locations=list(dict.fromkeys(places)),
            work_mode=_work_mode(job.get("workplaceType")),
            compensation=_pay(source, job),
            deadline=_deadline(job.get("application_deadline")),
            apply_url=apply_url,
            source_key=source,
        )
    except ValidationError:
        return None


@lru_cache(maxsize=1)
def _read(files: tuple[tuple[Path, str, str], ...]) -> dict[str, PreviewListing]:
    items = [
        item
        for path, organization, board in files
        for listing in _LISTINGS.validate_json(path.read_bytes())
        if (item := to_preview(listing, organization, board))
    ]
    # The readers are students in India: India first, and internships first within that.
    items.sort(
        key=lambda i: (
            not mentions_india(i.locations),
            i.type != OpportunityType.INTERNSHIP,
            i.organization,
            i.title,
        )
    )
    return {item.id: item for item in items}


def load_preview(root: Path = RUNS_DIR) -> dict[str, PreviewListing]:
    """Each board's newest saved file, so a failed or one-board run removes nothing."""
    runs = sorted((s.parent for s in root.glob("*/summary.json")), reverse=True)
    files = []
    for company in load_companies():
        name = f"{company.source}-{company.board}.json"
        path = next((run / name for run in runs if (run / name).is_file()), None)
        if path:
            files.append((path, company.name, company.board))
    return _read(tuple(files))
