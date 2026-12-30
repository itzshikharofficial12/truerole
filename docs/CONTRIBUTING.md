# Contributing to TrueRole

How we work in this repo. Read it once fully before your first PR. If something here is unclear or wrong, fix it in a PR.

---

## 1. Who owns what

Three developers, three areas. **You only change files in your own area.** CODEOWNERS automatically asks the owner to review anything in their area.

| Area | Owner | Paths |
|---|---|---|
| Collection & Ops | **Dev 1** (@tarunyaprogrammer) | `backend/truerole/engine/collectors/` · `engine/jobs/` · `api/ops/` · `models/sources.py` · `models/activity.py` · `web/src/app/admin/dashboards/` · `docker-compose.yml` · `.github/workflows/` |
| Data & Intelligence | **Dev 2** (@itzshikharofficial12) | `backend/truerole/engine/pipeline/` · `api/catalogue/` · `api/recs/` · `models/catalogue.py` · `db.py` · `web/src/app/admin/review/` |
| Student Product | **Dev 3** (@swas78) | `backend/truerole/engine/events_sources/` · `api/students/` · `models/students.py` · `web/` (everything outside `web/src/app/admin/`) |
| **Shared contracts** | **All three** | `backend/truerole/engine/schema.py` · `backend/migrations/` · `docs/` · `main.py` (router list only) |

**Need something in someone else's area?** Don't edit it. Do this instead:
- Small (a missing field, a bug): open an issue and tag the owner, or ask in the stand-up.
- A change to a shared contract (schema, a table someone else reads, an API shape): open a **Contract change** issue. All three must approve before anyone writes code.

Each dev's full role is described in [`PLAN.md` §2](PLAN.md#2-the-three-roles).

---

## 2. Daily workflow

```bash
# 1. Start from fresh main
git checkout main
git pull --rebase origin main

# 2. One branch per issue
git checkout -b feat/collectors-greenhouse

# 3. Work in small commits
git add -p
git commit -m "feat(collectors): fetch Greenhouse board jobs"

# 4. Before pushing, catch up with main and run checks
git fetch origin
git rebase origin/main
make lint && make test

# 5. Push and open a PR
git push -u origin feat/collectors-greenhouse
gh pr create --fill
```

**Rules**
- **Never push to `main`.** Everything goes through a PR.
- **Rebase, don't merge `main` into your branch.** It keeps history linear.
- **Rebase on `main` at least once a day.** The longer a branch lives, the worse the conflicts.
- **Don't force-push a branch someone else is reviewing** without telling them. Prefer `git push --force-with-lease` over `--force`.
- **One issue → one branch → one PR.** Don't mix unrelated changes.

---

## 3. Naming

### Branches
`<type>/<area>-<short-description>`, lowercase with hyphens.

```
feat/collectors-lever
fix/pipeline-dedupe-same-title
feat/web-onboarding-profile
chore/ci-cache-pip
docs/plan-week3-handoffs
```

### Commits: [Conventional Commits](https://www.conventionalcommits.org)
`<type>(<scope>): <what changed, imperative, lowercase>`

| Type | Use for |
|---|---|
| `feat` | A new capability |
| `fix` | A bug fix |
| `refactor` | A code change with no behaviour change |
| `test` | Adding or fixing tests |
| `docs` | Documentation only |
| `chore` | Tooling, deps, config |
| `ci` | CI workflows |

**Scopes:** `collectors`, `jobs`, `ops`, `pipeline`, `catalogue`, `recs`, `models`, `events-sources`, `students`, `web`, `admin`, `infra`, `docs`.

```
feat(pipeline): hold listings with broken apply links for review
fix(collectors): treat partial Lever response as failed fetch
feat(web): add apply-confirmation prompt on return
```

Good commit messages say **what and why**, not "update", "fix stuff" or "wip".

---

## 4. Pull requests

1. **Link the issue:** put `Closes #12` in the description.
2. **Keep it small:** aim for under ~400 changed lines. Split anything bigger.
3. **Fill in the template:** what and why, how you tested it, the checklist.
4. **UI changes:** add a screenshot.
5. **CI must be green** before review.
6. **Review:** at least **one approval from another dev**. If you touch someone else's area, **that owner must approve** (CODEOWNERS enforces it). Contract changes need **all three**.
7. **Merge:** use **squash and merge**. The PR title becomes the commit, so write it in commit format.
8. **Delete the branch** after merging.

### Reviewing
- Review within **24 hours**; it's part of your job, not a favour.
- Check: does it do what the issue says? Does it follow the Rules in `PLAN.md` §1? Are there tests? Does it touch only its own area?
- Be specific and kind: "This returns `[]` on a timeout; should it raise `FetchError`?" beats "this is wrong".
- Prefix optional suggestions with `nit:`.

---

## 5. Issues and planning

- Every piece of work has an issue, created from the **Task** template.
- Labels: the owner (`dev-1`, `dev-2`, `dev-3`) plus a type (`task`, `bug`, `contract`). Add `blocked` if you're waiting on someone.
- Milestones: `Week 1` … `Week 4`, `Hardening`.
- Move work forward daily. If you're stuck for more than **half a day**, say so at the stand-up.

---

## 6. Code standards

### Backend (Python 3.12+, FastAPI)
- Format and lint with **ruff** (`ruff format .`, `ruff check .`). CI fails otherwise.
- Use type hints on every function.
- Use Pydantic models for anything that crosses an API boundary. `engine/schema.py` is the shared format.
- **Don't swallow errors.** A collector that fails must raise `FetchError`, never return `[]`.
- **Don't invent data.** If a field is missing, store `None`.
- Read config from `truerole.config.settings`, never from hard-coded values.

### Web (Next.js, TypeScript, Tailwind)
- `npm run lint` must pass.
- All backend calls go through `web/src/lib/api.ts`.
- Put shared components in `web/src/components/`.
- Every page needs loading, empty and error states, and must work on mobile and by keyboard.

### Database migrations
- Each owner writes migrations **only for their own model file**.
- Rebase on `main` right before creating a migration: `alembic revision --autogenerate -m "add sources table"`.
- **Only one head is allowed.** CI checks `alembic heads`. If two exist after a rebase, re-point your migration's `down_revision` to the latest one.
- **Never edit a migration that has been merged.** Write a new one.
- Dev 2 reviews every migration.

### Tests
- Every PR that adds logic adds tests (`backend/tests/`).
- Pipeline rules (validation, de-duplication, expiry, eligibility, ranking) **must** have tests for both the pass and the fail case.
- Never call real external APIs in tests. Use saved sample responses (fixtures).

---

## 7. Security and data

- **Never commit secrets.** Use `.env` (gitignored); add new variables to `.env.example` with a blank or dummy value.
- **Never commit real student data,** not even in fixtures or screenshots.
- Every `/me/...` endpoint must only return the signed-in student's own records.
- Admin-only routes must check the admin role.
- Only add a data source whose terms allow it: a public API or feed, written permission, or an admin import. No scraping of LinkedIn, logins, CAPTCHAs or rate limits.

---

## 8. Definition of done

A task is done when:
- [ ] The "Done when" checks on the issue pass
- [ ] Tests are written and CI is green
- [ ] It has been reviewed and merged into `main`
- [ ] It works when run from `main` (not just on your branch)
- [ ] Docs are updated if it changed an API, schema or behaviour
- [ ] The issue is closed

---

## 9. Communication

| When | What |
|---|---|
| Daily, by 10:30 | Async stand-up in the group chat: *yesterday / today / blocked by* |
| Wednesday | 30-minute sync on contracts and blockers |
| Saturday night | The week's PRs merged |
| Sunday | Integration day: run everything from `main`, demo, plan next week |

If you'll miss a handoff date in `PLAN.md`, tell the person waiting on you **as soon as you know**, not on the day.
