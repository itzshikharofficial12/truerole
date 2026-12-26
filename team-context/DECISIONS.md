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
