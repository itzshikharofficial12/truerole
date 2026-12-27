"""Admin CSV/JSON import. Owner: Dev 3.

Check a file: `python -m truerole.engine.events_sources.admin_import listings.csv`

A CSV has a header row; a JSON file is a list of objects. Both use the field names of `ImportRow`.
In a CSV, separate several values with ";". Dates are YYYY-MM-DD. An empty cell means "not stated".

Each row is checked alone: good rows become `RawListing`, bad rows come back with their reasons.
An import is not a full list of what is open, so a row missing from a later file closes nothing.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Annotated, Any, Literal, Self

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    HttpUrl,
    ValidationError,
    model_validator,
)

from truerole.engine.collectors.base import Collector, FetchError
from truerole.engine.collectors.http import BOARD_NAME
from truerole.engine.schema import OpportunityType, RawListing, WorkMode

SOURCE_KEY = "admin_import"
EVENT_TYPES = {OpportunityType.HACKATHON, OpportunityType.COMPETITION}
EVENT_FIELDS = (
    "registration_deadline",
    "starts_at",
    "ends_at",
    "format",
    "team_size_min",
    "team_size_max",
    "themes",
    "prizes",
)
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}([T ].+)?")


def _split(value: Any) -> Any:
    if isinstance(value, str):
        return [part.strip() for part in value.split(";") if part.strip()]
    return value


def _iso(value: Any) -> Any:
    # Without this, pydantic reads a bare number such as "2027" as seconds since 1970.
    if not isinstance(value, str) or not ISO_DATE.fullmatch(value):
        raise ValueError("use YYYY-MM-DD")
    return value


Text = Annotated[str, Field(min_length=1)]
TextList = Annotated[list[Text], BeforeValidator(_split)]
Year = Annotated[int, Field(ge=2000, le=2100)]
Day = Annotated[date, BeforeValidator(_iso)]
# May be a date alone. The untouched text stays in the payload, so the pipeline can tell.
Moment = Annotated[datetime, BeforeValidator(_iso)]
Amount = Annotated[float, Field(ge=0, allow_inf_nan=False)]
TeamSize = Annotated[int, Field(ge=1)]


class ImportRow(BaseModel):
    """What a row may contain. Used only to check it; the row itself is stored untouched."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    type: OpportunityType
    title: Text
    organization: Text
    apply_url: HttpUrl
    external_id: Text | None = None  # the admin's own id; without one, the apply URL identifies it
    description: Text | None = None
    skills: TextList | None = None
    locations: TextList | None = None
    work_mode: WorkMode | None = None
    grad_years: Annotated[list[Year], BeforeValidator(_split)] | None = None
    min_pay: Amount | None = None
    max_pay: Amount | None = None
    currency: Text | None = None
    pay_period: Text | None = None
    deadline: Day | None = None

    # Hackathons and competitions only
    registration_deadline: Moment | None = None
    starts_at: Moment | None = None
    ends_at: Moment | None = None
    format: Literal["online", "offline", "hybrid"] | None = None
    team_size_min: TeamSize | None = None
    team_size_max: TeamSize | None = None
    themes: TextList | None = None
    prizes: Text | None = None

    @model_validator(mode="after")
    def _fields_agree(self) -> Self:
        if self.type in EVENT_TYPES:
            if self.deadline:
                raise ValueError("use registration_deadline, not deadline, for an event")
        elif used := [name for name in EVENT_FIELDS if getattr(self, name) is not None]:
            raise ValueError(f"only for hackathons and competitions: {', '.join(used)}")
        for low, high in (("min_pay", "max_pay"), ("team_size_min", "team_size_max")):
            first, last = getattr(self, low), getattr(self, high)
            if first is not None and last is not None and first > last:
                raise ValueError(f"{low} is more than {high}")
        # Compared by day: one may state a time zone and the other not.
        if self.starts_at and self.ends_at and self.starts_at.date() > self.ends_at.date():
            raise ValueError("starts_at is after ends_at")
        return self


class RejectedRow(BaseModel):
    row: int  # CSV: the spreadsheet row, header is 1. JSON: position in the list, first is 1.
    reasons: list[str]


class ImportResult(BaseModel):
    listings: list[RawListing]
    rejected: list[RejectedRow]


def _csv_rows(text: str) -> list[tuple[int, Any]]:
    try:
        table = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except csv.Error as error:
        raise FetchError(f"{SOURCE_KEY}: invalid CSV: {error}") from error
    header = [name.strip() for name in table[0]] if table else []
    required = {name for name, field in ImportRow.model_fields.items() if field.is_required()}
    problems = {
        "missing columns": required - set(header),
        "unknown columns": set(header) - set(ImportRow.model_fields),
        "repeated columns": {name for name in header if header.count(name) > 1},
    }
    if found := [f"{what}: {', '.join(sorted(n))}" for what, n in problems.items() if n]:
        raise FetchError(f"{SOURCE_KEY}: {'; '.join(found)}")
    return [
        # A row of the wrong width has shifted cells, so it is passed on as unusable.
        (number, dict(zip(header, cells, strict=True)) if len(cells) == len(header) else cells)
        for number, cells in enumerate(table[1:], start=2)
        if any(cell.strip() for cell in cells)
    ]


def _json_rows(text: str) -> list[tuple[int, Any]]:
    try:
        data = json.loads(text)
    except ValueError as error:
        raise FetchError(f"{SOURCE_KEY}: invalid JSON: {error}") from error
    if not isinstance(data, list):
        raise FetchError(f"{SOURCE_KEY}: expected a JSON list of listings")
    return list(enumerate(data, start=1))


READERS = {".csv": _csv_rows, ".json": _json_rows}


def _reasons(error: ValidationError) -> list[str]:
    return [
        ": ".join(
            part
            for part in (".".join(map(str, e["loc"])), e["msg"].removeprefix("Value error, "))
            if part
        )
        for e in error.errors()
    ]


def read_import(path: Path) -> ImportResult:
    """Check every row. Raises FetchError when the file as a whole cannot be read."""
    reader = READERS.get(path.suffix.lower())
    if reader is None:
        raise FetchError(f"{SOURCE_KEY}: expected a .csv or .json file")
    try:
        text = path.read_text(encoding="utf-8-sig")  # Excel adds a byte-order mark
    except (OSError, UnicodeDecodeError) as error:
        raise FetchError(f"{SOURCE_KEY}: cannot read {path.name}: {error}") from error

    fetched_at = datetime.now(UTC)
    result = ImportResult(listings=[], rejected=[])
    first_seen: dict[str, int] = {}
    for number, raw in reader(text):
        if not isinstance(raw, dict):
            reason = "wrong number of cells" if isinstance(raw, list) else "not an object"
            result.rejected.append(RejectedRow(row=number, reasons=[reason]))
            continue
        stated = {k: v for k, v in raw.items() if not (isinstance(v, str) and not v.strip())}
        try:
            row = ImportRow.model_validate(stated)
        except ValidationError as error:
            result.rejected.append(RejectedRow(row=number, reasons=_reasons(error)))
            continue
        url_hash = hashlib.sha256(str(row.apply_url).encode()).hexdigest()[:16]
        external_id = row.external_id or f"url-{url_hash}"
        if external_id in first_seen:
            reason = f"same listing as row {first_seen[external_id]}"
            result.rejected.append(RejectedRow(row=number, reasons=[reason]))
            continue
        first_seen[external_id] = number
        result.listings.append(
            RawListing(
                source_key=SOURCE_KEY,
                external_id=external_id,
                url=row.apply_url,
                fetched_at=fetched_at,
                payload=raw,
            )
        )
    return result


class AdminImportCollector(Collector):
    """Reads import files from one folder; `board` is the file name.

    Follows the collector rule that a partial result is a failure, so one bad row fails the file.
    Use `read_import` to keep the good rows and show the admin the bad ones.
    """

    source_key = SOURCE_KEY

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def fetch(self, board: str) -> list[RawListing]:
        if not BOARD_NAME.fullmatch(board):
            raise FetchError(f"{SOURCE_KEY}: invalid file name {board!r}")
        result = read_import(self._folder / board)
        if result.rejected:
            rows = ", ".join(str(r.row) for r in result.rejected)
            raise FetchError(f"{SOURCE_KEY}: rejected rows in {board}: {rows}")
        return result.listings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check an import file. Nothing is stored.")
    parser.add_argument("file", type=Path)
    path = parser.parse_args(argv).file
    try:
        result = read_import(path)
    except FetchError as error:
        print(error, file=sys.stderr)
        return 1
    for bad in result.rejected:
        print(f"row {bad.row}: {'; '.join(bad.reasons)}")
    print(f"{len(result.listings)} good, {len(result.rejected)} rejected. Nothing was stored.")
    return 1 if result.rejected else 0


if __name__ == "__main__":
    sys.exit(main())
