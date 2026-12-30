# Dev 2: Data & Intelligence

Last updated: 31 Dec

## Done

- Contract PR: `RawListing.board`/`organization`, `RoleFamily`, `CheckResult`, `ReasonCode` (`feat/models-schema-contract`)
- @itzshikharofficial12 named as Dev 2 in CODEOWNERS and the docs (`docs/plan-dev2`)
- Plan: [docs/DEV2_IMPLEMENTATION_PLAN.md](../../docs/DEV2_IMPLEMENTATION_PLAN.md), including answers to the
  open questions from Dev 1 and Dev 3 (section 4)

## Next, in order

1. Catalogue tables and migration
2. Normaliser and `ingest()`
3. `GET /opportunities` from the database
4. `/recs/feed` stub, Mon 4 Jan

## Open questions

- All: agree C1 (two new `RawListing` fields)
- Dev 1: may Dev 2 move the per-board mapping from `engine/jobs/preview.py` into `engine/pipeline/`? (D2)
- All: do coding contests belong in TrueRole? Dev 2's view: not for 20 Jan

## Not working yet

- Nothing in the pipeline, catalogue tables or recommendations is built
- `/opportunities` still serves Dev 1's unchecked local preview
- Overdue against `PLAN.md`: `schema.py` and tables (23 Dec), the `/opportunities` stub (28 Dec)
