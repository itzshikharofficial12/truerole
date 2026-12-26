"""Ashby public job-board connector. Owner: Dev 1."""

from truerole.engine.collectors.base import FetchError
from truerole.engine.collectors.http import JobBoardCollector
from truerole.engine.schema import RawListing

API_URL = "https://api.ashbyhq.com/posting-api/job-board"


class AshbyCollector(JobBoardCollector):
    source_key = "ashby"

    def fetch(self, board: str) -> list[RawListing]:
        url = f"{API_URL}/{self._board_path(board)}"
        data = self._get_json(url, {"includeCompensation": "true"})
        jobs = data.get("jobs") if isinstance(data, dict) else None
        if not isinstance(jobs, list):
            raise FetchError("ashby: unexpected response")
        # Unlisted jobs are reachable only by direct link; the company does not advertise them.
        public = [j for j in jobs if not (isinstance(j, dict) and j.get("isListed") is False)]
        return self._listings(public, "jobUrl")
