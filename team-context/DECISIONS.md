# Decisions

Add new rows at the bottom. To reverse a decision, add a new row that says so.

| Date | Area | Decision | Why |
|---|---|---|---|
| 26 Dec | Web | Screens show real backend states only, with no sample data | Developers can see what is built and what is not |
| 26 Dec | Collectors | One bad job fails the whole board | A skipped job would later look closed |
| 26 Dec | Collectors | Ashby jobs marked unlisted are skipped | The company does not advertise them |
| 26 Dec | Collectors | Lever EU boards: not supported for now | Nothing on the company list needs it |
| 26 Dec | Jobs | Company list is a JSON file, not a database table, for now | Who writes migrations is not agreed |
| 26 Dec | Jobs | A company is listed only if its board had a job in India when added | Checked against live boards, not memory |
| 26 Dec | Jobs | Results are saved to local files for now | Database storage needs Dev 2 |
| 26 Dec | Jobs | Scheduler postponed | Little value while results only go to local files |
| 26 Dec | Ops | Pause and events endpoints postponed | No admin sign-in yet, so they would be open to anyone |
| 26 Dec | Jobs | Reminders postponed | No students or applications to remind |
| 26 Dec | Repo | No AI tool branding in commits or files from now on; published history is not rewritten | Rewriting shared `main` can break other clones |
| 26 Dec | Jobs | Save only jobs that are not clearly outside India. Blank, "Remote", "APAC" and unrecognised places are kept | Students are in India; unknown is not "no" |
| 26 Dec | Jobs | The id of every job a board returns is still saved | A filtered job must not look closed |
| 26 Dec | Jobs | Two-letter US state codes are not treated as proof of being outside India | Several are also Indian state codes |
| 26 Dec | All | No paid services, including Zyte | No budget |
| 26 Dec | Catalogue | `/opportunities` serves an unchecked preview of collected files, on local machines only | To see real listings in the web app before the pipeline and database exist |
| 26 Dec | Catalogue | `GET /opportunities` returns `{items, total}` and takes `offset` and `limit` (proposal for Dev 2) | Page numbers need the total |
| 26 Dec | Web | App screens share one sidebar, one panel style and `app.css`; the landing and sign-in pages keep their own look | The screens did not feel like one product |
| 26 Dec | Ops | `/ops/sources` and `/ops/dashboards/collection` are read-only and answer on local machines only | No admin sign-in yet |
| 27 Dec | All | Each owner writes migrations for their own models, and Dev 2 reviews them | `CONTRIBUTING.md` and `migrations/env.py` disagreed |
| 27 Dec | Students | Emails are stored in lowercase, enforced by the database | One person must not get two accounts |
| 27 Dec | Sign-in | Google sign-in, for the college email domain only, through new `/auth` routes | Students already have college accounts |
| 27 Dec | Sign-in | Admins are marked by an `is_admin` column, changed only by hand in the database | No route can make someone an admin |
| 27 Dec | Sign-in | An email that returns with a different Google account is refused, not linked | The college may reuse an address |
| 30 Dec | Profiles | `profiles` is accepted for ranking as it is; skills stay free text and map to skill ids through aliases when read | Dev 3 asked; no change needed |
| 30 Dec | Events | A `registration_deadline` given as a date alone means 23:59 that day, India time | Dev 3 proposed; Dev 2 agrees |
