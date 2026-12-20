# NE_LoadForecast: notes for Claude

## Working on the project

- Python 3.12 with `uv`. Run `uv run poe check` (lint, types and unit tests) before you
  call a change done. `uv run poe test-integration` calls the live APIs.
- Make changes on a branch and merge them into `main` through a pull request, so CI runs
  first.
- Fixing a bug: write a test that reproduces it before you fix it.

## Data and secrets

- Secrets live in `.env`, which Git ignores. Never print, log or commit API keys or
  passwords. The EIA key travels in the URL, so anything that logs URLs must go through
  `ingest.http.redact`.
- Data lives in `data/lake` (Git ignores it). Monthly Parquet partitions are rewritten
  whole, so test downloads go to a separate lake (`NE_LOADFORECAST_LAKE_URI`), not
  `data/lake`.
- `uv run ne-loadforecast quality` overwrites the committed `docs/data_quality.md`. For a
  local check, pass `--out` with a path under `data/`.
