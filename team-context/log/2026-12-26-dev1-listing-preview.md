# Show collected listings and redesign the app screens

- Who: Dev 1
- Branch / PR: `feat/listing-preview`

## Done

- `engine/jobs/preview.py` turns saved files into what the web pages read
- `GET /opportunities` and `GET /opportunities/{id}` serve them when `ENVIRONMENT=local`
- Explore and detail pages show an "unchecked preview" warning
- New shared sidebar layout for every app screen
- Page numbers on Explore (20 a page) and Sources (12 a page)
- Overview and Sources show real numbers from collection runs
- Job descriptions keep their headings and lists (`engine/jobs/description.py`)
- Filter reads an office's name and address together
- Filter now recognises "NAMER" as outside India

## Not done, or decided against

- No validation, de-duplication, eligibility or ranking; those are Dev 2's
- Feed, tracker, profile and review have layouts only; nothing behind them is built
- No dark mode, no web tests, no fuzz testing

## Mistakes and fixes

- A New York role passed the filter because "NAMER" was not a known region

## Next

- Dev 2: replace the two route bodies in `api/catalogue/routes.py` with the database catalogue
- Dev 3: review the changes to `web/` (types, list, detail)
