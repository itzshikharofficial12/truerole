# Dev 3: Student Product

Last updated: 27 Dec

## Done

- @swas78 named as Dev 3 in CODEOWNERS and the docs
- Plan: [docs/DEV3_IMPLEMENTATION_PLAN.md](../../docs/DEV3_IMPLEMENTATION_PLAN.md). The questions in its section 4 are still open
- Admin CSV/JSON import: reads and checks files (PR #7)
- Hackathon source research: [docs/HACKATHON_SOURCES.md](../../docs/HACKATHON_SOURCES.md) (PR #8)
- `students` and `profiles` tables, with the first migration (`feat/models-students`)

## Next, in order

1. Sign-in (needs the sign-in decision), then `/me/profile`
2. Hackathon collector, once a platform gives permission

## Open questions

See section 4 of the plan. The urgent ones:

- All: sign-in method, and who creates the Google client
- All: do coding contests belong in TrueRole?
- Dev 2: is the `profiles` table right for ranking? It follows section 5 of the plan
- Dev 2: a `registration_deadline` given as a date alone should mean the end of that day

## Not working yet

- Sign-in, profile, saves and tracker save nothing
- No hackathon source; permission requests are not sent yet
- Imported listings are checked but not stored; that needs Dev 2's ingest
