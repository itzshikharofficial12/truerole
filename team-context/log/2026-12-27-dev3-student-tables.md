# Student and profile tables

- Who: Dev 3
- Branch / PR: `feat/models-students`

## Done

- `students` and `profiles` in `models/students.py`, and the project's first migration
- Tested on a real Postgres 18: upgrade, undo, upgrade again, defaults, rejected values, deleting a student
- Tests in the repo render the migration's SQL, so CI needs no database
- Recorded that each owner writes their own migrations, and corrected `migrations/env.py`

## Not done, or decided against

- No sign-in or admin columns: how to sign in and who is an admin are not decided
- No student name: nothing needs it yet
- Not tested on Postgres 16, the version in `docker-compose.yml`; Docker was not running
- `saves`, `applications` and `notes` come later

## Mistakes and fixes

- none

## Next

- Dev 2: review the migration and the profile fields
- Next migration by anyone: rebase first, so it follows `5d4373aa5d49`
