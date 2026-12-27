# Admin CSV/JSON import

- Who: Dev 3
- Branch / PR: `feat/events-sources-admin-import`

## Done

- `engine/events_sources/admin_import.py` reads a CSV or JSON file and checks each row alone
- Good rows become `RawListing` with the row untouched; bad rows come back with their row number and reasons
- Check a file: `python -m truerole.engine.events_sources.admin_import file.csv`
- Sample file: `backend/tests/fixtures/admin_import.csv`

## Not done, or decided against

- Nothing is stored; there is no ingest function yet
- No upload page or API route; there is no admin sign-in yet
- Not added to the run command's `COLLECTORS`; that list is Dev 1's, and an import is not a scheduled board
- A misspelled CSV column fails the whole file, so its values are not silently lost
- Two rows with the same apply URL need their own `external_id`, or the second is rejected
- Excel `.xlsx` files are not read; save as CSV first

## Mistakes and fixes

- none

## Next

- Dev 2: ingest should read `payload` with the field names of `ImportRow`
