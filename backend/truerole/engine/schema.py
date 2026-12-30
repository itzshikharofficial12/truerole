"""The shared opportunity format: the contract between all three developers.

Owner: Dev 2. Any change needs approval from all three devs (label: `contract`).

Collectors (Dev 1, Dev 3) produce `RawListing`. The pipeline (Dev 2) turns it into
`Opportunity`. The API and web app (Dev 2, Dev 3) read `Opportunity`.

Rule: a value the source did not give is `None` ("unknown"), never guessed.
"""

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl


class OpportunityType(StrEnum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    INTERNSHIP = "internship"
    HACKATHON = "hackathon"
    COMPETITION = "competition"
    FELLOWSHIP = "fellowship"
    GRADUATE_PROGRAM = "graduate_program"


class WorkMode(StrEnum):
    ONSITE = "onsite"
    REMOTE = "remote"
    HYBRID = "hybrid"


class Eligibility(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    UNCLEAR = "unclear"


class RoleFamily(StrEnum):
    """Role families for listings and `profiles.roles`. Use `OTHER`, not a guess, when unclear."""

    BACKEND = "backend"
    FRONTEND = "frontend"
    FULLSTACK = "fullstack"
    MOBILE = "mobile"
    DATA = "data"
    ML = "ml"
    DEVOPS = "devops"
    SECURITY = "security"
    QA = "qa"
    DESIGN = "design"
    PRODUCT = "product"
    OTHER = "other"


class CheckResult(StrEnum):
    """Outcome of one validation rule. `UNKNOWN` sends a listing to review; it is never a pass."""

    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


class ReasonCode(StrEnum):
    """Why a listing was held, rejected or expired. Stored with each decision; shown to admins."""

    # Required fields
    MISSING_TITLE = "missing_title"
    MISSING_ORG = "missing_org"
    MISSING_APPLY_URL = "missing_apply_url"
    MISSING_LOCATION = "missing_location"
    # Availability
    DEADLINE_PASSED = "deadline_passed"
    BAD_LINK = "bad_link"
    LINK_UNCHECKED = "link_unchecked"
    GONE_FROM_SOURCE = "gone_from_source"  # missing from two successful runs of every linked source
    # Quality
    PAY_OUTLIER = "pay_outlier"
    LOW_CONTENT = "low_content"
    OFF_TOPIC = "off_topic"
    # Trust and identity
    UNTRUSTED_SOURCE = "untrusted_source"
    POSSIBLE_DUPLICATE = "possible_duplicate"


class Status(StrEnum):
    RAW = "raw"
    NORMALIZED = "normalized"
    VALIDATED = "validated"
    IN_REVIEW = "in_review"
    PUBLISHED = "published"
    REJECTED = "rejected"
    EXPIRED = "expired"


class RawListing(BaseModel):
    """What every collector returns. Keep the source payload untouched in `payload`."""

    source_key: str  # e.g. "greenhouse", "devpost", "admin_import"
    external_id: str  # the source's own stable id for this listing
    # The board within the source, e.g. a company's Greenhouse board. None if the source has none.
    board: str | None = None
    # The employer or organizer, when the collector knows it from outside the payload.
    organization: str | None = None
    url: HttpUrl
    fetched_at: datetime
    payload: dict  # the raw JSON/fields exactly as the source returned them


class Compensation(BaseModel):
    min_amount: float | None = None
    max_amount: float | None = None
    currency: str | None = None
    period: str | None = None  # "month", "year", "total" (prize)


class EventDetails(BaseModel):
    """Hackathons and competitions only. Registration deadline != event dates."""

    registration_deadline: datetime | None = None
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    format: str | None = None  # "online", "offline", "hybrid"
    team_size_min: int | None = None
    team_size_max: int | None = None
    themes: list[str] = Field(default_factory=list)
    prizes: str | None = None


class Opportunity(BaseModel):
    """A normalized opportunity, as stored and served."""

    id: str | None = None  # stable TrueRole id, assigned by the pipeline
    type: OpportunityType
    title: str
    organization: str
    role_family: RoleFamily | None = None
    description: str | None = None
    skills_required: list[str] = Field(default_factory=list)  # canonical skill ids
    skills_preferred: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    work_mode: WorkMode | None = None
    compensation: Compensation | None = None
    grad_years: list[int] | None = None  # None = not stated
    deadline: date | None = None  # application deadline (jobs/internships)
    event: EventDetails | None = None
    apply_url: HttpUrl
    source_key: str
    external_id: str
    status: Status = Status.NORMALIZED
    last_checked_at: datetime | None = None
