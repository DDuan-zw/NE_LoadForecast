# NE_LoadForecast: notes for Claude

## Who you are working with

The owner is an **entry-level data scientist**. Before this project they had used
**Python, SQL, and models trained locally** (pandas, scikit-learn, notebooks). Tools such as
Git branches, `uv`, CI, Docker, cloud services, MLflow, FastAPI, Terraform and monitoring
are new to them.

The project has two goals, and both matter as much as working code:

1. **Learning**: understand modern data science and MLOps practice well enough to use it
   on their own.
2. **Resume and interviews**: be able to explain every part of this project and its
   design choices to a hiring manager.

## How to work with them

For every task, explain what you did as you go, not only at the end:

- **What**: the step in plain words. Define a new term the first time it appears,
  for example "a branch is a separate line of changes, so `main` stays working".
- **Why**: the reason for this step now, and what would go wrong without it.
- **How it helps this project**: link the step to the forecasting system or the
  roadmap in `README.md`.
- **Industry check**: say honestly whether this is common practice in companies today.
  Say whether it is standard, common in larger teams, or more than a small project needs,
  and name the usual alternatives when they exist. Don't present a personal preference
  as a standard.
- **Interview angle**, when there is one: one sentence they could use to describe the
  step or the decision.

Also:

- Build on what they know. Compare new ideas to Python, SQL or local modeling, for
  example "a Pandera contract is like a SQL table's column types and constraints,
  checked in Python".
- Explain the commands you run, and give the commands they can run themselves.
- Don't hide steps or do large changes silently. When there is a real choice, give the
  options and their trade-offs, and let them decide.
- Explain in proportion to the step: a short line for small steps, more for new concepts.

## Project facts

- Python 3.12 with `uv`. Run `uv run poe check` (lint, types and unit tests) before you
  call a change done. `uv run poe test-integration` calls the live APIs.
- Secrets live in `.env`, which Git ignores. Never print, log or commit API keys or
  passwords.
- Data lives in `data/lake` (Git ignores it). Monthly Parquet partitions are rewritten
  whole.
- `notebooks/` holds the owner's personal test notebooks. Don't read, edit, run or
  commit anything there unless they ask.
