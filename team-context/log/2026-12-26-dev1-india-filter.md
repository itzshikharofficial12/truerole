# Keep only jobs that may be open to India

- Who: Dev 1
- Branch / PR: `feat/jobs-india-filter`

## Done

- Ashby collector now asks for pay details
- `engine/jobs/location.py`: drops a job only when every place on it is recognised as outside India
- Each board also gets an `.ids.json` file of every job id it returned

## Not done, or decided against

- Fewer requests: boards mostly cannot filter by country, so everything is still fetched
- Descriptions are not read, so "open to India" written only there is not detected

## Mistakes and fixes

- The earlier India count was too low; see [MISTAKES.md](../MISTAKES.md)

## Next

- Ask Dev 2 whether filtering should stay here or move into the pipeline
