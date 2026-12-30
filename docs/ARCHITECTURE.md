# TrueRole: Architecture

A living document. The data model and API contract sections are filled in at kickoff (22 Dec) and changed only through **Contract change** issues.

## Stack

| Layer | Choice |
|---|---|
| Backend API | Python 3.12+, FastAPI |
| Engine (collectors, pipeline, jobs) | Python, same package (`backend/truerole/engine/`), APScheduler |
| Database | PostgreSQL 16, SQLAlchemy 2, Alembic |
| Web | Next.js (App Router), TypeScript, Tailwind |
| Local dev | Docker Compose (Postgres) |
| CI | GitHub Actions: ruff, pytest, migration-head check, ESLint, Next build |

## Repo layout

```
truerole/
├── backend/
│   ├── truerole/
│   │   ├── main.py              # FastAPI app; mounts each owner's router
│   │   ├── config.py            # settings from env
│   │   ├── db.py                # engine, session, Base            (Dev 2)
│   │   ├── api/
│   │   │   ├── ops/             # /ops: source health, events       (Dev 1)
│   │   │   ├── catalogue/       # /opportunities: search, review    (Dev 2)
│   │   │   ├── recs/            # /recs: feed, high-chance          (Dev 2)
│   │   │   └── students/        # /auth, /me: profile, saves, applications (Dev 3)
│   │   ├── engine/
│   │   │   ├── schema.py        # shared opportunity format         (all 3)
│   │   │   ├── collectors/      # Greenhouse, Lever, Ashby          (Dev 1)
│   │   │   ├── events_sources/  # hackathons, admin import          (Dev 3)
│   │   │   ├── jobs/            # scheduler, expiry, link checks    (Dev 1)
│   │   │   └── pipeline/        # normalise, validate, dedupe       (Dev 2)
│   │   └── models/              # one file per owner
│   ├── migrations/              # Alembic
│   └── tests/
├── web/
│   └── src/
│       ├── app/                 # student pages                     (Dev 3)
│       │   └── admin/
│       │       ├── review/      # review queue                      (Dev 2)
│       │       └── dashboards/  # ops dashboards                    (Dev 1)
│       ├── components/          #                                   (Dev 3)
│       └── lib/api.ts           # backend client                    (Dev 3)
├── docs/
└── .github/
```

## How a listing flows

```
          ┌────────────── Engine ──────────────────────────────────────────┐
 Source ──> Collector ──> RawListing ──> normalise ──> validate ──> dedupe ──┐
 (ATS,      (Dev 1/3)     (stored        (Dev 2)       (Dev 2)      (Dev 2)  │
  hackathon,              untouched)                                         │
  import)                                     ┌──────────────────────────────┘
                                              ▼
                       trusted + all checks pass ──> PUBLISHED ──> catalogue / feed APIs
                       doubtful / untrusted      ──> IN_REVIEW ──> admin approves/rejects
                       fails a hard rule         ──> REJECTED
                       deadline / 2 missed runs / dead link ──> EXPIRED
          └────────────────────────────────────────────────────────────────┘
```

**Listing states:** `raw → normalized → validated → in_review → published → expired`, or `rejected`.
Every transition stores a reason code, the policy/parser version and a timestamp.

## Key rules in code

| Rule | Where it's enforced |
|---|---|
| A failed fetch is not "closed" | Collectors raise `FetchError`; the expiry job only counts **successful** runs |
| Unknown stays `None` | `schema.py` defaults; the normaliser never fills gaps |
| Eligibility before ranking | `recs` filters on eligibility first, then scores; `unclear` is returned as its own value |
| Clicking ≠ applied | The `apply_click` event and the `applied` status are separate records |
| Own data only | `/me/*` routes filter by the signed-in student id |

## Data model

*(Filled in at kickoff: each owner lists their tables.)*

| Table | Owner | Purpose |
|---|---|---|
| `sources` | Dev 1 | Source registry: type, trust level, schedule, active, last run |
| `companies` | Dev 1 | Company → job-board type + board name |
| `collection_runs` | Dev 1 | Each run: source, status, counts, errors |
| `link_checks` | Dev 1 | Apply-link check history |
| `activity_events` | Dev 1 | Views, clicks, apply opens, saves, dismissals, confirmations, status changes |
| `reminders` | Dev 1 | Sent reminders (for no-duplicate checks) |
| `raw_records` | Dev 2 | Untouched source payloads; a new row only when the content changes |
| `opportunities` | Dev 2 | Stable id (`opp_` + 16 hex), status, current revision, closed time and reason |
| `opportunity_sources` | Dev 2 | (source, board, external id) → opportunity; one opportunity can have several |
| `opportunity_revisions` | Dev 2 | Each normalised version + status; only complete versions can be published |
| `validation_results` | Dev 2 | Per-revision check results; anything but a pass has a reason code |
| `review_items` | Dev 2 | Review queue entries + admin decision; at most one open per revision |
| `skills`, `skill_aliases` | Dev 2 | Shared skills list |
| `rec_feedback` | Dev 2 | Dismiss / show fewer / hide company (Week 3) |
| `students` | Dev 3 | Account (college login), admin flag |
| `student_sessions` | Dev 3 | Signed-in browsers (hashed tokens) |
| `profiles` | Dev 3 | Grad year, degree, branch, preferences, skills (have / want) |
| `saves` | Dev 3 | Saved opportunities |
| `applications` | Dev 3 | Tracker entry + current stage |
| `application_events` | Dev 3 | Stage history with timestamp and how it was updated |
| `notes` | Dev 3 | Private notes and dates |

## API contract

*(Filled in at kickoff. Stubs ship on the Monday of the week they're needed; see PLAN.md.)*

| Method & path | Owner | Week | Purpose |
|---|---|---|---|
| `GET /health` | — | 0 | Liveness |
| `GET /ops/sources` | Dev 1 | 2 | Source list + health |
| `POST /ops/sources/{id}/pause` | Dev 1 | 2 | Pause/resume a source |
| `POST /ops/events` | Dev 1 | 3 | Record an activity event |
| `GET /ops/dashboards/{name}` | Dev 1 | 4 | Dashboard data |
| `GET /opportunities` | Dev 2 | 2 | Search + filters (published only) |
| `GET /opportunities/{id}` | Dev 2 | 2 | Detail |
| `GET /opportunities/review` | Dev 2 | 2 | Review queue (admin) |
| `POST /opportunities/review/{id}` | Dev 2 | 2 | Approve / reject (admin) |
| `GET /recs/feed` | Dev 2 | 3 | Ranked eligible feed with reasons |
| `POST /recs/feedback` | Dev 2 | 3 | Dismiss / show fewer / hide company |
| `GET /recs/high-chance` | Dev 2 | 4 | High-chance opportunities |
| `GET /auth/login`, `GET /auth/callback` | Dev 3 | 2 | Sign in with Google |
| `POST /auth/logout` | Dev 3 | 2 | Sign out |
| `GET /auth/me` | Dev 3 | 2 | Who is signed in: `email`, `is_admin` |
| `POST /auth/dev` | Dev 3 | 2 | Sign in without Google; local development only |
| `GET/PUT /me/profile` | Dev 3 | 2 | Profile + preferences |
| `GET/POST/DELETE /me/saves` | Dev 3 | 3 | Saves |
| `GET/POST/PATCH /me/applications` | Dev 3 | 3 | Tracker |
| `POST /me/applications/{id}/notes` | Dev 3 | 4 | Notes and dates |
