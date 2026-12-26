"""Routes for /opportunities. Owner: Dev 2.

Scope: Search and filter published opportunities; opportunity detail; review queue.

For now these two routes serve an unchecked preview of collected listings, on a local machine only.
Replace their bodies with the database catalogue.
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from truerole.config import settings
from truerole.engine.jobs.preview import PreviewListing, load_preview

router = APIRouter()


class ListingPage(BaseModel):
    items: list[PreviewListing]
    total: int  # matches across every page


def _preview() -> dict[str, PreviewListing]:
    # Unchecked data must never be served as the catalogue on a shared deployment.
    if settings.environment != "local":
        raise HTTPException(status_code=404)
    return load_preview()


@router.get("")
def search(
    role: str = "",
    company: str = "",
    location: str = "",
    source: str = "",
    type: str = "",
    work_mode: str = "",
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ListingPage:
    def has(needle: str, text: str) -> bool:
        return needle.strip().casefold() in text.casefold()

    matches = [
        item
        for item in _preview().values()
        if has(role, item.title)
        and has(company, item.organization)
        and has(location, " | ".join(item.locations))
        and has(source, item.source_key)
        and (not type or item.type == type)
        and (not work_mode or item.work_mode == work_mode)
    ]
    # The list does not need descriptions, which are most of the bytes.
    page = matches[offset : offset + limit]
    return ListingPage(
        items=[item.model_copy(update={"description": None}) for item in page],
        total=len(matches),
    )


@router.get("/{opportunity_id}")
def detail(opportunity_id: str) -> PreviewListing:
    item = _preview().get(opportunity_id)
    if item is None:
        raise HTTPException(status_code=404)
    return item
