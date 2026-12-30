# Catalogue tables

- Who: Dev 2
- Branch / PR: `feat/models-catalogue`

## Done

- `models/catalogue.py`: `raw_records`, `opportunities`, `opportunity_sources`, `opportunity_revisions`,
  `validation_results`, `review_items`, `skills`, `skill_aliases`
- Migration `7c1e2a9d4b10`, after Dev 3's `0b2dae0b8f1c`. Every constraint and index is named
- Rules held by the database, each tried by hand on Postgres:
  - the same raw content is stored once, even when the board is NULL (`NULLS NOT DISTINCT`)
  - only a complete revision (type, title, organization, apply URL) can be published
  - a failed or unknown check must carry a reason
  - a closed opportunity must carry a reason
  - at most one open review item per revision, and it must carry at least one reason
- Tried on Postgres 17: upgrade, `alembic check` (models match), undo to `0b2dae0b8f1c`, upgrade again
- Offline tests render the migration SQL, as Dev 3's student-table tests do
- `alembic.ini`: `path_separator = os`, which removes a deprecation warning from every migration test

## Not done, or decided against

- Not tried on Postgres 16 (the `docker-compose.yml` version); Docker did not start. Everything used
  needs 15 or later
- `role_family` and reason codes are plain text with no database check, so this PR does not wait on
  the `schema.py` contract PR
- `rec_feedback` comes in Week 3
- Nothing writes to these tables yet; that is `ingest()`

## Mistakes and fixes

- The generated migration created `opportunities` with a foreign key to `opportunity_revisions`, which
  did not exist yet. That key is now added after both tables and dropped first on undo

## Next

- Dev 3: applications and saves can reference `opportunities.id` (text)
- Dev 2: normaliser and `ingest()`
