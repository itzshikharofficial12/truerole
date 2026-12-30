# TrueRole: Build Plan (22 Dec 2026 → 20 Jan 2027)

**Team:** 3 developers · **Delivery:** Wednesday 20 January 2027
**Order of work:** the engine first (Weeks 1–2), then personalisation, recommendations and the student UI (Weeks 3–4).

---

## 1. What we are building

TrueRole is one portal where NST students find verified tech **jobs, internships and hackathons** that fit them, apply on the official site, and track every application to the end. Behind it runs an automated **engine** that collects listings, cleans them, removes duplicates, checks them and expires them, so what students see can be trusted.

It has three parts:

| Part | Who uses it | What it does |
|---|---|---|
| **Engine** | Nobody directly | Collects from Greenhouse, Lever, Ashby and hackathon sources → normalises → validates → de-duplicates → publishes, holds for review, or expires |
| **Student app** | Students | Profile → recommended feed and explore → apply on the official site → track applications and hackathons |
| **Admin side** | NST career team | Review queue for doubtful listings, source controls, dashboards |

### Rules that hold from day one

1. **Only allowed sources.** We use public APIs, feeds we have permission for, and admin imports. We do not scrape LinkedIn, or Unstop without written permission.
2. **Unknown stays unknown.** If a listing doesn't state pay or eligible graduation years, we store and show "unknown". We never guess.
3. **A failed fetch never closes a listing.** Only a confirmed deadline, two successful runs that no longer show the listing, or a broken apply link closes it.
4. **Clicking "Apply" ≠ applied.** The student confirms it themselves.
5. **Eligibility comes before ranking.** A high match score never hides a failed graduation-year check.
6. **Students see only their own data.** Staff see totals across students.
7. **Every publish or hold decision is stored with its reason.**

---

## 2. The three roles

Each developer **owns one area for all four weeks**: its folders, tables and API routes. Nobody edits another person's area. If you need a change there, open a `contract` issue or ask the owner. This is how three people build in parallel without clashing.

### Dev 1 (@tarunyaprogrammer): Collection & Ops ("getting data in and keeping the system healthy")
You own everything that **brings data in on a schedule** and everything that **watches the system**.
- Greenhouse, Lever and Ashby connectors, plus the company list (which companies, which job board)
- Source registry: type, trust level, schedule, active/paused, last run status
- The scheduler: collection runs, retries, expiry runs, weekly link checks, reminders
- Activity tracking (views, clicks, saves, dismissals, confirmations, status changes)
- Email and WhatsApp reminders
- Operations dashboards in the admin area
- Infra: Docker, CI, staging deploy

**Folders:** `backend/truerole/engine/collectors/`, `engine/jobs/`, `api/ops/`, `models/sources.py`, `models/activity.py`, `web/src/app/admin/dashboards/`, `docker-compose.yml`, `.github/workflows/`

### Dev 2 (@itzshikharofficial12): Data & Intelligence ("turning raw data into trusted, ranked opportunities")
You own the **shared data format** and everything that **decides** something about a listing or a match.
- The shared opportunity format (`engine/schema.py`) and the database session
- Normaliser: raw source data → shared format
- Skills list (one vocabulary with synonyms), plus pulling skills, role and graduation year from listing text
- Validation: required fields, apply link, deadline, eligibility, relevance, unusual pay
- Duplicate detection and merging
- Publish / hold / reject decisions with reasons, and the **admin review queue** (API + page)
- Catalogue API (search, filters, detail)
- Per-student eligibility check, ranking, recommended-feed API with reasons
- High-chance recommendations

**Folders:** `backend/truerole/engine/pipeline/`, `engine/schema.py`, `api/catalogue/`, `api/recs/`, `models/catalogue.py`, `db.py`, `migrations/` (reviewer), `web/src/app/admin/review/`

### Dev 3 (@swas78): Student Product ("everything the student touches")
You own the **student experience** end to end: the web app and the student APIs behind it. You also bring in **hackathons**.
- Hackathon and competition sources, plus admin CSV/JSON import (implementing Dev 1's `Collector` interface)
- Web app setup, design basics, college login
- Profile onboarding and editable preferences (UI + `/me` API)
- Explore (search and filters), opportunity detail page, recommended feed UI
- Apply-confirmation flow, saves
- Applications tracker (job stages and hackathon stages), private notes and dates, one-tap outcome reporting
- Mobile layout and accessibility

**Folders:** `backend/truerole/engine/events_sources/`, `api/students/`, `models/students.py`, `web/` (except `web/src/app/admin/`)

### How the three areas connect

```
 Dev 1 collectors ─┐                         ┌─> Dev 2 catalogue API ─┐
                   ├─> RawListing ─> Dev 2 pipeline ─> Opportunity     ├─> Dev 3 web app
 Dev 3 hackathons ─┘                         └─> Dev 2 recs API ──────┘
                                                        ▲
              Dev 3 profile + applications ─────────────┘ (read by Dev 2 for ranking)
              Dev 3 web app ──> Dev 1 activity events ──> Dev 1 dashboards
```

---

## 3. Timeline

| When | Phase | Goal |
|---|---|---|
| **Tue 22 Dec** | Kickoff (all 3 together) | Agree the contracts, then split up |
| **Tue 22 – Sun 27 Dec** | **Week 1: Collect** | Real listings flow into Postgres in the shared format |
| **Mon 28 Dec – Sun 3 Jan** | **Week 2: Clean and publish** | A trusted catalogue: validated, de-duplicated, expiring, reviewable, served by API |
| **Mon 4 – Sun 10 Jan** | **Week 3: Personalise** | Login → profile → ranked, eligible feed → apply → confirm |
| **Mon 11 – Sun 17 Jan** | **Week 4: Follow-through and insight** | Full tracker, reminders, one-tap updates, dashboards, high-chance |
| **Sun 17 Jan, 23:59** | **Feature freeze** | No new features after this |
| **Mon 18 – Tue 19 Jan** | Hardening | Bug fixes only, staging deploy, full walkthrough |
| **Wed 20 Jan** | **Delivery** | Demo and handover |

Holidays: **Fri 25 Dec** and **Fri 1 Jan**. Weeks 1 and 2 are planned with that slack.

### The weekly rhythm

| Day | What happens |
|---|---|
| **Monday** | Each dev ships the **stub or mock** of any interface someone else needs this week (see "Handoffs"), so nobody waits |
| **Every day, by 10:30** | Async stand-up in the group chat: *yesterday / today / blocked by* |
| **Wednesday** | 30-minute sync: check contracts and unblock |
| **Saturday night** | All of the week's PRs merged into `main` |
| **Sunday** | **Integration day:** run the whole system from `main`, demo the week's "done when", fix what's broken, open next week's issues |

---

## 4. Kickoff: Tue 22 Dec (all three, ~2–3 hours)

Do this together before anyone writes feature code. These are the contracts that let you work apart afterwards.

1. **Read** this plan, `docs/CONTRIBUTING.md` and `docs/ARCHITECTURE.md`.
2. **Shared opportunity format:** review `backend/truerole/engine/schema.py` (Dev 2 leads). Add or remove fields now, because changing it later costs everyone.
3. **Tables:** each owner lists their tables in `docs/ARCHITECTURE.md` (§ Data model).
4. **API contract:** fill in the endpoint table in `docs/ARCHITECTURE.md` (§ API contract): path, owner, request and response.
5. **Repo:** everyone clones, runs `make setup && make db && make test`, and confirms it works.
6. **Issues:** turn each person's Week 1 tasks into GitHub issues (template: *Task*), with the label `dev-1`/`dev-2`/`dev-3` and milestone `Week 1`.
7. **Decide:** college login method (Google on the college domain?) and the first ~100 companies and hackathon sources.

---

## 5. Week by week

Each week has one **goal**, a **"done when"** checklist that is demoed on Sunday, each person's tasks, and the **handoffs** between people.

### Week 1: Collect (Tue 22 – Sun 27 Dec)

**Goal:** listings from every source land in Postgres in the shared format.

**Done when (Sunday demo):**
- [ ] `make db && make migrate` creates the tables
- [ ] One command runs a collection, and real listings from Greenhouse, Lever and Ashby appear in the database
- [ ] At least one hackathon source and the admin CSV import also land listings
- [ ] Each raw record is stored untouched, alongside its normalised version
- [ ] A failed fetch is recorded as failed, not as "zero listings"

| Dev 1: Collection & Ops | Dev 2: Data & Intelligence | Dev 3: Student Product |
|---|---|---|
| Source registry table + seed data | Final `schema.py` + tables for opportunity, revision, raw record | Hackathon source research: which platforms allow access (public API/feed/permission) |
| Company registry: ~100 tech companies hiring in India or remotely, with their job board and board name | First migration | First hackathon collector |
| Greenhouse, Lever and Ashby collectors | Normaliser: raw → `Opportunity` for all 3 job boards + hackathons | Admin CSV/JSON import (validated row by row, with a reason for each rejected row) |
| Scheduler + retries + run log | Skills list v1: ~200 skills with synonyms | Web app shell: layout, navigation, design basics |
| Apply for WhatsApp Business API access (approval takes time) | Extract skills, role family and graduation year from listing text (rules) | College login (decide the method at kickoff) |

**Handoffs:**
- Dev 2 → all: `schema.py` agreed and tables migrated by **Wed 23 Dec**
- Dev 1 → Dev 3: `Collector` interface (already in repo) + how to register a source with the scheduler, by **Wed 23 Dec**

### Week 2: Clean and publish (Mon 28 Dec – Sun 3 Jan)

**Goal:** only trusted listings get published; everything else is held for review or rejected with a reason.

**Done when (Sunday demo):**
- [ ] A clean listing from a trusted source publishes with no human action
- [ ] A broken-link, untrusted or low-quality listing appears in the **admin review queue** with its reason; approve or reject works
- [ ] The same job seen twice (or from two sources) shows up once
- [ ] Listings expire when the deadline passes, after two missed job-board runs, or on a broken link
- [ ] The weekly link check runs and keeps a history
- [ ] `GET /opportunities` returns published listings with filters
- [ ] A student can sign in, fill in a profile, browse Explore and open a detail page

| Dev 1: Collection & Ops | Dev 2: Data & Intelligence | Dev 3: Student Product |
|---|---|---|
| Expiry job (3 rules) | Validation rules, each with a reason code | Profile onboarding (grad year, degree, branch, types, roles, skills, locations, remote, min stipend) |
| Weekly link checker + validation history | Duplicate detection + merging, without losing source records | Editable preferences page |
| Source health (last run, counts, failures) + pause/resume a source (`/ops`) | Publish / hold / reject state machine | `/me/profile` API |
| More companies added to the registry | Review queue API + admin review page | Explore page: search + filters (location, role, company, source, work mode, type) |
| | Catalogue API: list, filter, detail | Opportunity detail page: hackathons show registration deadline and event dates separately; unknown pay shows "unknown" |

**Handoffs:**
- Dev 2 → Dev 3: `GET /opportunities` **stub returning mock data on Mon 28 Dec**, real data by **Thu 31 Dec**
- Dev 3 → Dev 2: `/me/profile` response shape fixed by **Wed 30 Dec** (Dev 2 needs it for ranking in Week 3)

### Week 3: Personalise (Mon 4 – Sun 10 Jan)

**Goal:** each student gets a ranked feed of opportunities they're eligible for, with reasons, and can apply and confirm.

**Done when (Sunday demo):**
- [ ] The feed only shows published listings the student is eligible for; "eligibility unclear" is labelled, never hidden as a pass
- [ ] Listings are ranked by skill overlap, role fit, how new they are, deadline urgency and source trust, with 1–2 reasons on each card
- [ ] Changing the profile changes the feed
- [ ] "Apply" opens the official page; when the student returns, they're asked "Did you apply?" and only "Yes" marks it Applied
- [ ] Saves work; the tracker shows Saved → Applied → OA → Interview → Offer/Rejected
- [ ] Views, clicks, apply opens, saves and dismissals are recorded as events

| Dev 1: Collection & Ops | Dev 2: Data & Intelligence | Dev 3: Student Product |
|---|---|---|
| Activity events: `POST /ops/events` + table | Eligibility check per student: passed / failed / unclear | Recommended feed UI with reasons, dismiss and "show fewer like this" |
| Email provider set up; reminder templates | Ranking function, versioned, storing each factor's score | Apply-confirmation flow |
| WhatsApp templates (if approved) | `GET /recs/feed` returning reasons + eligibility status | Saves |
| Collection stays healthy as volume grows | Dismiss / show-fewer feedback stored and applied | Tracker v1 (job stages) + `/me/applications` API |

**Handoffs:**
- Dev 2 → Dev 3: `GET /recs/feed` **stub on Mon 4 Jan**, real by **Thu 7 Jan**
- Dev 1 → Dev 3: `POST /ops/events` live by **Tue 5 Jan**
- Dev 3 → Dev 1 and Dev 2: `/me/applications` shape fixed by **Wed 6 Jan** (Dev 1 needs it for reminders, Dev 2 for outcomes)

### Week 4: Follow-through and insight (Mon 11 – Sun 17 Jan)

**Goal:** every feature on the required list works from start to finish. **Feature freeze Sunday 23:59.**

**Done when (Sunday demo):**
- [ ] Tracker supports every job stage and hackathon stage (Registered → Submitted → Result), with private notes and dates
- [ ] Students get an opt-in reminder (email, plus WhatsApp if approved) and can update their status with one tap from it
- [ ] "No response" is recorded as its own status, not as a rejection
- [ ] Admin dashboards show collection health, listing quality, sign-ups, recommendation performance and application outcomes
- [ ] High-chance recommendations work on seeded data and stay switched off until a minimum group size of real data exists
- [ ] Staging deploy runs the whole system

| Dev 1: Collection & Ops | Dev 2: Data & Intelligence | Dev 3: Student Product |
|---|---|---|
| Reminder scheduler (opt-in, no duplicates, frequency control) | High-chance recommendations (similar students who reached OA or further, with a minimum group size) | Full tracker stages, including hackathons |
| Secure, time-limited one-tap links in reminders | Seeded demo data, clearly labelled | Private notes and dates |
| Ops dashboards: collection, quality, sign-ups, recs, outcomes | Ranking checks: does the top 10 make sense for 5 test profiles? | One-tap outcome page (opened from reminder links) |
| Staging deploy | Review queue polish | Mobile layout, keyboard access, empty/error states |

**Handoffs:**
- Dev 1 → Dev 3: reminder link format (signed token → which page) by **Mon 11 Jan**
- Dev 3 → Dev 1: outcome events emitted by the tracker by **Wed 13 Jan**

### Hardening (Mon 18 – Tue 19 Jan)

Bug fixes only; no new features. Everyone:
- Walk through the full flow on staging as a student, then as an admin
- Check that one student can't read another student's data
- Check that a failed collection run doesn't close listings
- Freeze `main`; tag `v1.0.0` on Tuesday night

### Delivery (Wed 20 Jan)

Demo: a new student signs up → profile → feed → apply → tracks it → gets a reminder → updates the status in one tap. Then the admin reviews a held listing and opens the dashboards.

---

## 6. Feature → owner → week

| Feature | Owner | Week |
|---|---|---|
| ATS integrations (Greenhouse, Lever, Ashby) | Dev 1 | 1 |
| Hackathon sources + admin import | Dev 3 | 1 |
| Source registry | Dev 1 | 1 |
| Shared skills taxonomy | Dev 2 | 1 |
| Listing validation | Dev 2 | 2 |
| Deduplication | Dev 2 | 2 |
| Admin review queue | Dev 2 | 2 |
| Listing expiry | Dev 1 | 2 |
| Weekly link checks | Dev 1 | 2 |
| Student profiles + editable preferences | Dev 3 | 2 |
| Explore search and filters | Dev 3 (UI) + Dev 2 (API) | 2 |
| Recommended feed | Dev 2 (API) + Dev 3 (UI) | 3 |
| Recommendation ranking | Dev 2 | 3 |
| Apply confirmation | Dev 3 | 3 |
| Activity tracking | Dev 1 | 3 |
| My Applications tracker | Dev 3 | 3–4 |
| Application notes and dates | Dev 3 | 4 |
| Outcome reminders (email/WhatsApp) | Dev 1 | 4 |
| One-tap outcome reporting | Dev 3 (UI) + Dev 1 (links) | 4 |
| Operational dashboards | Dev 1 | 4 |
| High-chance recommendations | Dev 2 | 4 |
| Future matching (learning-to-rank, résumé parsing, semantic match) | — | After 20 Jan |

---

## 7. Risks and fallbacks

| Risk | Fallback |
|---|---|
| WhatsApp Business approval doesn't arrive in time | Launch with email only; WhatsApp follows when approved |
| No hackathon platform gives access | Admin import covers hackathons for launch |
| Job-board listings rarely state graduation years, so many show "eligibility unclear" | Label it clearly in the UI; let students filter it out |
| No real outcome data by 20 Jan for high-chance recommendations | Ship it switched off until enough data exists; demo on labelled seed data |
| A week slips | Cut from Week 4 polish, never from the Rules in §1; the freeze date doesn't move |
| Someone is blocked by another dev's API | Monday stubs (§3) exist so this doesn't happen; raise it at the 10:30 stand-up |
