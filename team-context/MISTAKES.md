# Mistakes and lessons

Add new rows at the bottom.

| Date | What happened | Lesson |
|---|---|---|
| 26 Dec | The mascot was centred on top of the name, which read "TRU…OLE" | Look at real screenshots at desktop and phone widths before calling a page done |
| 26 Dec | Aborting fetches on unmount caused unhandled `AbortError` in the browser | Ignore stale responses instead (`web/src/lib/useEndpoint.ts`) |
| 26 Dec | The Dev 1 plan described the fork's settings as if they were the main repo's | Check `itzshikharofficial12/truerole`, not your fork, before writing about the project |
| 26 Dec | PR #2 was far over one task: about 1,300 lines, including Dev 2 and Dev 3 areas | Keep one task per PR; agree before editing another owner's area |
| 26 Dec | A logo commit went straight to `main`, on request | Use a PR, even for small changes |
| 26 Dec | Collector code was written before the plan was agreed with its owner | Agree the plan first, then write code |
| 26 Dec | A local `npm` step left `web/package-lock.json` changed without anyone meaning to | Check `git status` and do not commit lockfile changes you did not make |
| 26 Dec | An India job count (1,087) was reported from a match on big cities only, so it was too low | Look at the real values before quoting a number from a pattern match |
| 26 Dec | Explore stopped at 100 results with no way to see more | Any list that can grow needs pages |
| 26 Dec | Job descriptions lost their headings and bullets and became a wall of text | Read a real page as a student would before calling it done |
| 26 Dec | The filter judged an office name without its address, so US jobs stayed | Keep parts of one place together |
| 27 Dec | A text search of three terms pages found no scraping rules, only because the text loads with JavaScript | Read terms in a browser; an empty search is not permission |
| 27 Dec | Alembic generated a unique constraint with no name, so the migration could not be undone | Read generated migrations, name every constraint, and run the undo |
| 30 Dec | Dev 2's `schema.py` and catalogue tables, due 23 Dec, were not delivered, so Dev 1 and Dev 3 built around the gap (file sink, unstored imports) | When a handoff will be late, say so on the day it is due, as `CONTRIBUTING.md` §9 asks |
| 31 Dec | Alembic generated a foreign key to a table created later in the same migration, which would fail on upgrade | For tables that point at each other, add the key with `op.create_foreign_key` after both, and run the upgrade on a real database |
