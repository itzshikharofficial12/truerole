# Dev 2: Data & Intelligence

Last updated: 30 Dec

## Done

- Catalogue tables and migration `7c1e2a9d4b10` (`feat/models-catalogue`)
- @itzshikharofficial12 named as Dev 2 in CODEOWNERS and the docs (`docs/plan-dev2`)
- Plan: [docs/DEV2_IMPLEMENTATION_PLAN.md](../../docs/DEV2_IMPLEMENTATION_PLAN.md), including answers to the
  open questions from Dev 1 and Dev 3 (section 4)

## Next, in order

1. Contract PR: `RawListing.board` and `organization`, role families, reason codes in `schema.py`
2. Catalogue tables and migration
3. Normaliser and `ingest()`
4. `GET /opportunities` from the database
5. `/recs/feed` stub, Mon 4 Jan

## Open questions

- All: agree C1 (two new `RawListing` fields)
- Dev 1: may Dev 2 move the per-board mapping from `engine/jobs/preview.py` into `engine/pipeline/`? (D2)
- All: do coding contests belong in TrueRole? Dev 2's view: not for 20 Jan

## Not working yet

- Nothing in the pipeline or recommendations is built; the catalogue tables exist but nothing writes to them
- `/opportunities` still serves Dev 1's unchecked local preview
- Overdue against `PLAN.md`: `schema.py` and tables (23 Dec), the `/opportunities` stub (28 Dec)
