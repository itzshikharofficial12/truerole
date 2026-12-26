"""Routes for /ops. Owner: Dev 1.

Scope: Source health, pause a source, activity events, dashboards data.

There is no admin sign-in yet, so these read-only routes answer on a local machine only.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from truerole.config import settings
from truerole.engine.jobs.history import latest_results
from truerole.engine.jobs.preview import load_preview
from truerole.engine.jobs.runner import Result
from truerole.engine.schema import OpportunityType


def local_only() -> None:
    if settings.environment != "local":
        raise HTTPException(status_code=404)


router = APIRouter(dependencies=[Depends(local_only)])


class CollectionDashboard(BaseModel):
    boards: list[Result]
    internships: int


@router.get("/sources")
def sources() -> list[Result]:
    return latest_results()


@router.get("/dashboards/collection")
def collection() -> CollectionDashboard:
    internships = sum(i.type == OpportunityType.INTERNSHIP for i in load_preview().values())
    return CollectionDashboard(boards=latest_results(), internships=internships)
