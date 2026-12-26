# Dev 1: Collection & Ops

Last updated: 26 Dec

## Done

- Local preview of collected listings in the web app (`feat/listing-preview`)
- Greenhouse, Lever and Ashby collectors (PR #3, open)
- Company list (37 boards) and `python -m truerole.engine.jobs` (PR #3, open)
- First version of the web app and the agent guide (PR #2, merged)

## Next, in order

This order replaces the one in section 6 of `docs/DEV1_IMPLEMENTATION_PLAN.md`.

0. India filter: built on `feat/jobs-india-filter`, committed, PR to be raised
1. Message Dev 2 and Dev 3 about the open questions below
2. Database tables for companies and runs (needs the migration question answered)
3. Expiry rules and link checker
4. Scheduler
5. Later: source health, pause, events, reminders

## Open questions

- Dev 2: a function that stores one company's listings
- All: `RawListing` has no company or board field. Proposal: add both
- All: `CONTRIBUTING.md` says each owner writes migrations; `migrations/env.py` says only Dev 2 does

## Not working yet

- Listings are not stored in a database or normalised. Dev 2 may prefer to do the India filtering
- Old run folders (about 98 MB each) are not deleted
