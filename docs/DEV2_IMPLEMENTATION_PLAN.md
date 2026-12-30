# Dev 2 implementation plan: Data & Intelligence

Owner: @itzshikharofficial12 · Written Wed 30 Dec 2026 · Delivery Wed 20 Jan 2027 · Status: draft; section 5 needs the team

## 1. In simple terms

Dev 1 brings listings in, and Dev 3 builds what students touch. Dev 2 sits between them and decides things: what each listing means, whether it can be trusted, whether it is a duplicate, when it has closed, who is eligible, and in what order a student sees it. Every one of those decisions is stored with its reason.

## 2. What Dev 2 owns

`engine/pipeline/` · `engine/schema.py` (lead; changes need all three) · `api/catalogue/` · `api/recs/` · `models/catalogue.py` · `db.py` · `web/src/app/admin/review/` · reviewer of every migration
(backend paths are under `backend/truerole/`)

Tables: `raw_records`, `opportunities`, `opportunity_sources`, `opportunity_revisions`, `validation_results`, `review_items`, `skills`, `skill_aliases`, `rec_feedback`.
Routes: `GET /opportunities`, `GET /opportunities/{id}`, `GET /opportunities/review`, `POST /opportunities/review/{id}`, `GET /recs/feed`, `POST /recs/feedback`, `GET /recs/high-chance`.
Functions others call: `ingest()` (Dev 1, Dev 3), `expire()` and `published_for_checks()` (Dev 1).

## 3. Where things stand

Checked on `main` at `eed2d3f`, 30 Dec. CI is green; 191 backend tests pass.

| Part | State |
|---|---|
| `engine/pipeline/`, `models/catalogue.py`, `api/recs/` | Empty |
| `engine/schema.py` | Unchanged since the first commit; never agreed at a kickoff |
| `api/catalogue/routes.py` | Serves Dev 1's unchecked preview from local run files, on local machines only. It is meant to be replaced |
| `web/src/app/admin/review/` | Layout built by Dev 1 in PR #2; nothing behind it |
| Migrations | Two from Dev 3 (`students`, `profiles`, sign-in). None for the catalogue |

**What the others have built**

| | Done | Waiting on Dev 2 for |
|---|---|---|
| Dev 1 (@tarunyaprogrammer) | Greenhouse, Lever and Ashby collectors with retries and fixtures · 37-board company list · run command saving to local files · India location filter · listing preview and the web redesign · read-only source health · `make dev` | Storing listings (`ingest`), closing listings (`expire`), `board`/`organization` on `RawListing` |
| Dev 3 (@swas78) | Admin CSV/JSON import (checked, not stored) · hackathon source research (none allow access yet) · `students` and `profiles` tables · Google sign-in, sessions, `current_student`, `require_admin` · web sign-in | Storing imports (`ingest`), the real `GET /opportunities`, a stable opportunity id, a profile review, `/recs/feed` |

**Late against `PLAN.md`:** `schema.py` and the catalogue tables (due 23 Dec), the `/opportunities` stub (due 28 Dec). The real `/opportunities` is due Thu 31 Dec. **Dev 2 is the critical path for both other developers.** Everything below is ordered to unblock them first.

## 4. Answers owed to the others

Dev 2's answers to questions in the Dev 1 and Dev 3 plans. Ones marked **contract** need all three to agree.

| # | Asked by | Question | Answer |
|---|---|---|---|
| C1 | Dev 1 | `RawListing` has no company or board | **Contract:** add `board: str \| None` and `organization: str \| None`, both defaulting to `None` so nothing breaks |
| C2 | Dev 1 | How raw listings reach the pipeline | `ingest(session, listings, run_id) -> IngestResult` in `engine/pipeline/ingest.py`. Dev 1 writes a database sink that calls it, in place of `FileSink` |
| C3 | Dev 1 | How the expiry job closes a listing | `expire(session, opportunity_id, reason)` and `published_for_checks(session)`, which returns id, apply URL, deadline and source links |
| C5 | Dev 1 | A job seen from two sources | `expire()` closes a listing on "missing from runs" only when **every** linked source has stopped showing it. A deadline or a dead link closes it at once |
| — | Dev 1 | Should India filtering move into the pipeline? | Not now. It stays in collectors (a decision recorded on 26 Dec). The pipeline adds a relevance check later |
| Q5 | Dev 3 | What does an application point to? | `opportunities.id`: text, stable, never reused. Dev 3 can add the foreign key once the catalogue tables are merged (target 31 Dec) |
| Q6 | Dev 3 | Where do imported rows go? | Through the same `ingest()`. `source_key="admin_import"`, the payload uses `ImportRow`'s field names, and the source is untrusted, so every import goes to review |
| — | Dev 3 | Is `profiles` right for ranking? | **Yes, as it is.** `grad_year` drives eligibility, and `skills_have`, `roles`, `looking_for`, `locations` and `open_to_remote` drive ranking. Skills can stay free text: the pipeline maps them to skill ids through aliases when it reads them. `roles` should use the role-family names in §6 |
| — | Dev 3 | A `registration_deadline` given as a date alone | **Agreed:** the end of that day, India time (23:59 Asia/Kolkata) |
| — | Dev 3 | Do coding contests belong in TrueRole? | Dev 2's view: not for 20 Jan. They are not on the required feature list. Team decision |
| — | Dev 3 | `min_stipend` is INR per month | A listing's pay is compared only when it is in INR per month. Otherwise the stipend check is "unknown", never a fail |

## 5. Decisions needed from the team

| # | Question | Proposal | Blocks |
|---|---|---|---|
| D1 | C1 above (two new `RawListing` fields) | Agree in the PR for item 2 in §7 | `ingest` for Dev 1's boards |
| D2 | The per-board field mapping (title, locations, pay, description) already lives in Dev 1's `engine/jobs/preview.py` | Dev 2 moves it into `engine/pipeline/normalize.py` with its tests, instead of writing it twice. Dev 1 agrees and reviews | The normaliser |
| D3 | When to retire the preview | Once the database catalogue serves real listings, `/opportunities` reads only from the database and `preview.py` is deleted | — |

## 6. How it will be built

**Tables.**
- `raw_records`: every listing exactly as it was fetched, with a content hash.
- `opportunities`: the stable id, the current revision, status and availability.
- `opportunity_sources`: links (source, board, external id) to an opportunity. This is how duplicates keep their history.
- `opportunity_revisions`: each normalised version.
- `validation_results`: each check's result and reason code.
- `review_items`: the reason and the admin's decision.
- `skills` and `skill_aliases`.

**Ingest.** Store the raw record and skip it if its hash is unchanged, so replaying a run changes nothing. Then normalise, validate, de-duplicate and decide.

**Normalise.** Map each source to `Opportunity` (see D2). Pull out skills, role family and graduation years with rules, never guessing.
- Role families: `backend`, `frontend`, `fullstack`, `mobile`, `data`, `ml`, `devops`, `security`, `qa`, `design`, `product`, `other`.

**Validate.** Each rule gives `pass`, `fail` or `unknown`, with a reason code:
- `missing_title`, `missing_org`, `missing_apply_url`, `missing_location`
- `deadline_passed`, `bad_link`
- `pay_outlier`, `low_content`, `off_topic`

**Decide.**
- Trusted source and every check passes: **publish**.
- Any `unknown`, or an untrusted source (imports): **review**.
- A hard fail: **reject**.

Each decision stores the reason, the policy version and the time.

**De-duplicate, cautiously.** The same (source, board, external id) is always the same opportunity. Two sources are linked automatically only when their apply URLs are the same after cleaning. A match on company + title + location alone goes to review and is never merged on its own.

**Eligibility.** For each student and listing, `passed`, `failed` or `unclear`. A missing graduation year on either side means `unclear`. This is computed before ranking and never changed by it.

**Ranking v1.** A score of 0 to 1 per listing:

| Part | Weight |
|---|---|
| skill overlap | 0.40 |
| role fit | 0.25 |
| how new | 0.15 |
| deadline soon | 0.10 |
| source trust | 0.10 |

Each part's score and the ranking version are stored. Each card gets 1–2 reasons taken from those parts. "Dismiss" and "hide company" remove listings; "show fewer like this" lowers that role family.

**High-chance.** Opportunities where at least *N* similar students (same branch, graduation year ±1, overlapping skills) reached OA or further. *N* defaults to 5 and the team agrees the final value. It is switched off until enough real data exists, and the demo uses clearly labelled seed data.

## 7. PR order

One task each, under about 400 changed lines.

| # | PR | Unblocks | Target |
|---|---|---|---|
| 1 | `docs(repo)`: Dev 2 owner, this plan | Everyone knows the order | 30 Dec |
| 2 | `feat(models)` **contract**: `RawListing.board`/`organization`, role families, reason codes in `schema.py` | D1 | 31 Dec |
| 3 | `feat(models)`: catalogue tables + migration | Dev 3's foreign key (Q5) | 31 Dec |
| 4 | `feat(pipeline)`: normaliser (D2) + `ingest()`, safe to replay | Dev 1's database sink, Dev 3's import storage | 2 Jan |
| 5 | `feat(catalogue)`: `GET /opportunities` and `/{id}` from the database, same `{items, total}` shape | Dev 3's Explore on real data | 3 Jan |
| 6 | `feat(recs)`: `/recs/feed` stub with the final response shape | Dev 3's feed UI | **Mon 4 Jan** |
| 7 | `feat(pipeline)`: skills list v1 + skill, role and graduation-year extraction | Ranking, filters | 4 Jan |
| 8 | `feat(pipeline)`: validation + publish/review/reject with reasons | A trusted catalogue | 5 Jan |
| 9 | `feat(pipeline)`: de-duplication + `expire()` + `published_for_checks()` | Dev 1's expiry and link checks | 6 Jan |
| 10 | `feat(catalogue)`: review queue API + admin page, behind `require_admin` | Admins | 7 Jan |
| 11 | `feat(recs)`: eligibility + ranking v1 + reasons: the real `/recs/feed` | Personalised feed | 8 Jan |
| 12 | `feat(recs)`: `POST /recs/feedback` | Dismiss, show fewer, hide company | 10 Jan |
| 13 | `feat(recs)`: high-chance, switched off, + labelled seed data | Week 4 demo | 13 Jan |
| 14 | `test(recs)`: does the top 10 make sense for 5 test profiles + review queue polish | Quality | 15 Jan |

16–17 Jan: slack for anything that slipped. 18–19 Jan: bug fixes only.

## 8. Tests

- Ingest: replaying the same run changes nothing; a changed listing makes a new revision; a failed fetch closes nothing
- Each validation rule: a pass case and a fail case, plus `unknown` where it applies
- De-duplication: a same-URL match is linked; a title-only match goes to review and is not merged
- `expire()`: a listing two sources show stays open until both stop showing it
- Eligibility: passed, failed and unclear, and a high score never changes them
- Ranking: the stored parts add up to the score; the same input always gives the same order
- `/opportunities` and `/recs`: only published listings; the review queue refuses non-admins
- No network calls. Fixtures only, with invented students

## 9. What others get from Dev 2

| Who | What | When |
|---|---|---|
| Dev 3 | Profile review and the Q5/Q6 answers (§4) | 30 Dec, in this PR |
| Dev 1, Dev 3 | `RawListing.board`/`organization` (contract) | 31 Dec |
| Dev 3 | Catalogue tables, so applications can reference `opportunities.id` | 31 Dec |
| Dev 1, Dev 3 | `ingest()` | 2 Jan |
| Dev 3 | Real `GET /opportunities` | 3 Jan |
| Dev 3 | `/recs/feed` stub | 4 Jan |
| Dev 1 | `expire()`, `published_for_checks()` | 6 Jan |
| Dev 3 | Real `/recs/feed` | 8 Jan |
| Dev 1 | Validation and recommendation numbers for the dashboards | 13 Jan |

## 10. What Dev 2 needs from others

| What | From | When |
|---|---|---|
| Agreement on C1 and D2 | Dev 1, Dev 3 | 31 Dec |
| A database sink calling `ingest()` | Dev 1 | After 2 Jan |
| `/me/applications` shape, for high-chance | Dev 3 | 6 Jan |

## 11. Risks

| Risk | What we do |
|---|---|
| Dev 2 is a week behind and on both other developers' critical path | Unblocking work first (PRs 2–6). Keep the preview running until PR 5 lands so Dev 3 is never without data |
| Most job-board listings give no graduation year, so the feed fills with "eligibility unclear" | Label it clearly; let students filter it out; never treat it as a pass |
| Normalising three sources and imports takes longer than planned | Move Dev 1's tested mapping (D2) instead of rewriting it |
| De-duplication merges two different jobs | Automatic merging only on the same apply URL; everything else goes to review |
| Time runs short | Cut ranking polish and high-chance seed data first, never the product rules |
