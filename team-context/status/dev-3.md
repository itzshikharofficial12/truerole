# Dev 3: Student Product

Last updated: 27 Dec

## Done

- @swas78 named as Dev 3 in CODEOWNERS and the docs
- Plan: [docs/DEV3_IMPLEMENTATION_PLAN.md](../../docs/DEV3_IMPLEMENTATION_PLAN.md). Section 4 lists what is still open
- Admin CSV/JSON import: reads and checks files (PR #7)
- Hackathon source research: [docs/HACKATHON_SOURCES.md](../../docs/HACKATHON_SOURCES.md) (PR #8)
- `students` and `profiles` tables, with the first migration (PR #9)
- Google sign-in on the server, with `current_student` and `require_admin` (PR #10)
- Sign-in page, account and sign-out in the menu (`feat/web-sign-in`)

## Next, in order

1. `/me/profile` and the profile page
2. Hackathon collector, once a platform gives permission

## Open questions

See section 4 of the plan. The urgent ones:

- All: who creates the Google client, and is the college on Google Workspace?
- Dev 1: `require_admin` in `api/students/auth.py` is ready to protect `/ops`
- All: do coding contests belong in TrueRole?
- Dev 2: is the `profiles` table right for ranking? It follows section 5 of the plan
- Dev 2: a `registration_deadline` given as a date alone should mean the end of that day

## Not working yet

- Sign-in is not tried with real Google yet
- Admin links show for everyone; the pages work only on a local API
- Profile, saves and tracker save nothing
- No hackathon source; permission requests are not sent yet
- Imported listings are checked but not stored; that needs Dev 2's ingest
