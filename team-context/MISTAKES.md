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
