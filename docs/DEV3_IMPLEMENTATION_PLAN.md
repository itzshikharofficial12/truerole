# Dev 3 implementation plan: Student Product

Owner: @swas78 · Written Sun 27 Dec 2026 · Delivery Wed 20 Jan 2027 · Status: approved by Dev 3; section 4 still needs the team

## 1. In simple terms

Dev 1 brings listings in and Dev 2 decides which can be trusted. Dev 3 builds what the student touches:
sign in, fill in a profile, find something, apply, and keep track of it. Dev 3 also brings in hackathons.

## 2. What Dev 3 owns

`engine/events_sources/` · `api/students/` · `models/students.py` · `web/` except `web/src/app/admin/`
(backend paths are under `backend/truerole/`)

Tables: `students`, `profiles`, `saves`, `applications`, `application_events`, `notes`.
Routes: `/me/profile`, `/me/saves`, `/me/applications`, `/me/applications/{id}/notes`.

## 3. Where things stand

Checked on `main` at `654f78f`, 27 Dec.

| Part | State |
|---|---|
| Explore and detail pages | Work, on Dev 1's unchecked local preview |
| Sign-in, profile, feed, tracker, outcome pages | Layout only; nothing is saved |
| `/me/*` routes, `models/students.py` | Empty |
| `events_sources/` | Empty: no hackathon source, no admin import |
| Migrations | None from anyone. The database has not been set up on this machine yet |

Week 1 work (hackathon source, admin import, login) is late. The web shell part of it is done.

## 4. Decisions needed

Work marked "blocks" does not start until the decision is made.

| # | Question | Proposal | Who decides | Blocks |
|---|---|---|---|---|
| Q1 | How do students sign in? | **Agreed 27 Dec:** Google sign-in, limited to `ALLOWED_EMAIL_DOMAIN`, checked on the server | All; someone must create the Google client | PR 5 |
| Q2 | Who writes migrations? `CONTRIBUTING.md` says each owner; `migrations/env.py` says only Dev 2 | **Agreed 27 Dec:** each owner writes their own, Dev 2 reviews | All | PR 3 |
| Q3 | Where do sign-in routes live? None are in the API contract | **Agreed 27 Dec:** a new `/auth` router, owned by Dev 3 (one line in `main.py`) | All (contract change) | PR 5 |
| Q4 | Who is an admin? | **Agreed 27 Dec:** an `is_admin` column on `students`, set by hand in the database | All | PR 5 |
| Q5 | What does an application point to? The preview's ids may not match Dev 2's final ids | Store the opportunity id as text with no foreign key until Dev 2's table exists; no real student data before then | Dev 2 | PR 8 |
| Q6 | Where do imported rows go? There is no ingest function yet | The import returns `RawListing`; Dev 2's ingest stores them | Dev 1, Dev 2 | Storage only, not PR 2 |

## 5. Shapes to agree

### `GET/PUT /me/profile` (due to Dev 2 by Wed 30 Dec)

| Field | Type | Notes |
|---|---|---|
| `grad_year` | int or null | Dev 2's eligibility check reads this |
| `degree`, `branch` | text or null | |
| `looking_for` | list of `OpportunityType` | |
| `roles` | list of text | Same names as `Opportunity.role_family` |
| `skills_have`, `skills_want` | list of text | Dev 2's skill ids once that list exists |
| `locations` | list of text | |
| `open_to_remote` | bool or null | |
| `min_stipend` | int or null | INR per month |

An unanswered field is `null` or an empty list and means "unknown". It is never filled in for the student.

### `/me/applications` (due to Dev 1 and Dev 2 by Wed 6 Jan)

`id`, `opportunity_id`, `kind` (`job` or `hackathon`), `stage`, `applied_at`, `updated_at`.

- Job stages: applied, assessment, interview, offer, rejected, no_response
- Hackathon stages: registered, submitted, result
- "Saved" is a row in `saves`, not an application. The tracker page shows both.
- Every stage change adds a row to `application_events` with the time and how it was made.

## 6. How it will be built

**Admin import.** One reader for CSV and JSON. Each row is checked alone: good rows become `RawListing`, bad
rows are returned with their row number and reasons. A file that cannot be read raises `FetchError`. A row
missing from a later file never closes a listing.

**Hackathon source.** Research first: for each platform, record its terms, its public API or feed, and a link
to the evidence. Code is written only for a source that clearly allows access. If none does, the admin import
covers hackathons, which is the fallback in `PLAN.md` §7.

**Sign-in.** A server-side session in an HttpOnly cookie. The server checks the Google token, that the email
is verified, and the domain. An empty `ALLOWED_EMAIL_DOMAIN` refuses everyone outside `ENVIRONMENT=local`.
Dev 3 provides `current_student` and `require_admin` (gap C6 in Dev 1's plan). A development sign-in works
only when `ENVIRONMENT=local`.

**Own data only.** Every `/me` query filters by the signed-in student. Another student's record answers 404.
No route takes a student id from the request. Each route gets a test with two students.

**Apply flow.** "Apply" opens the official site and records nothing as applied. When the student returns, the
page asks "Did you apply?", and only "Yes" creates the application.

**Web.** Existing screens are connected one at a time through `web/src/lib/api.ts`. Every screen keeps
loading, empty, error and signed-out states.

## 7. PR order

One task each, aiming for under 400 changed lines.

| # | PR | Needs | Target |
|---|---|---|---|
| 1 | `docs(repo)`: Dev 3 owner and this plan | Nothing | 27 Dec |
| 2 | `feat(events-sources)`: admin CSV/JSON import | Nothing | 28 Dec |
| 3 | `feat(models)`: `students` and `profiles` tables, first migration | Q2 | 29 Dec |
| 4 | `docs(events-sources)`: which hackathon platforms allow access | Nothing | 29 Dec |
| 5 | `feat(students)`: sign-in, `current_student`, `require_admin` | Q1, Q3, Q4, PR 3 | 31 Dec |
| 6 | `feat(students)`: `/me/profile` and the profile page | PR 5; shape agreed 30 Dec | 2 Jan |
| 7 | `feat(events-sources)`: first hackathon source | PR 4 finds one | 3 Jan |
| 8 | `feat(students)`: saves and applications, tables and routes | Q5, PR 5 | 6 Jan |
| 9 | `feat(web)`: save button, apply confirmation, tracker | PR 8 | 8 Jan |
| 10 | `feat(web)`: recommended feed with reasons and dismiss | Dev 2's `/recs/feed` | 9 Jan |
| 11 | `feat(web)`: send activity events | Dev 1's `/ops/events` | 10 Jan |
| 12 | `feat(students)`: all stages, private notes and dates | PR 8 | 13 Jan |
| 13 | `feat(web)`: one-tap outcome page | Dev 1's link format, 11 Jan | 15 Jan |
| 14 | `fix(web)`: mobile, keyboard and empty-state pass | All screens | 17 Jan |

18 and 19 January: bug fixes only.

## 8. Tests

- Import: a good row, each kind of bad row, an unreadable file, an empty file
- Sign-in: wrong domain, unverified email, expired session, empty domain setting
- Every `/me` route: signed out, own record, another student's record
- Tracker: opening the apply link alone never creates an application
- No network calls. Test data is invented, never real students
- Web: lint and build in CI, plus a manual check at phone and desktop widths. No web test tool is set up

## 9. What others get from Dev 3

| Who | What | When |
|---|---|---|
| Dev 2 | Profile shape | 30 Dec |
| Dev 1 | `require_admin`, `current_student` | 31 Dec |
| Dev 1, Dev 2 | Applications shape | 6 Jan |
| Dev 1 | Outcome events from the tracker | 13 Jan |

## 10. Risks

| Risk | What we do |
|---|---|
| The sign-in decision slips | Everything under `/me` waits on it. Build against the local development sign-in |
| No hackathon platform allows access | Launch with the admin import only |
| Dev 2's feed is late | Keep the honest "not built" state; build the tracker first |
| Time runs short | Cut Week 4 polish first, never the product rules |
| A leak between students | The two-student test on every route is required before merge |
