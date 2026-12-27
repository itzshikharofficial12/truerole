# Dev 3: Student Product

Last updated: 27 Dec

## Done

- @swas78 named as Dev 3 in CODEOWNERS and the docs
- Plan: [docs/DEV3_IMPLEMENTATION_PLAN.md](../../docs/DEV3_IMPLEMENTATION_PLAN.md). The questions in its section 4 are still open
- Admin CSV/JSON import: reads and checks files (`feat/events-sources-admin-import`)

## Next, in order

1. `students` and `profiles` tables (needs the migration question answered)
2. Hackathon source research
3. Sign-in, then `/me/profile`

## Open questions

See section 4 of the plan. The urgent ones:

- All: sign-in method, and who creates the Google client
- All: who writes migrations
- Dev 2: a `registration_deadline` given as a date alone should mean the end of that day

## Not working yet

- Sign-in, profile, saves and tracker save nothing
- No hackathon source
- Imported listings are checked but not stored; that needs Dev 2's ingest
