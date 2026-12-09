# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

`geoaddr` is a proof of concept for geocoding (address to coordinates), reverse geocoding (coordinates to address), and address matching using PostgreSQL and PostGIS. As of 2026-12-01 it is a FastAPI scaffold: endpoints exist but `services.py` functions raise `NotImplementedError` (returned as HTTP 501).

- Requires Python >= 3.15. Dependencies are managed with uv; `uv.lock` is committed.
- Django was considered and put on hold in favor of FastAPI. `.gitignore` still has Django entries.
- Address data source, geographic coverage, and user interface are undecided. `src/geoaddr/sql/002_addresses.sql` is a placeholder schema until the data source is chosen.

## Commands

```sh
uv sync                                  # install dependencies (and the package, editable)
uv run fastapi dev src/geoaddr/main.py   # run the API with reload
uv run geoaddr migrate                   # apply src/geoaddr/sql/*.sql to the database
uv run ruff check                        # lint
uv run ruff format                       # format
uv run pytest                            # run all tests
uv run pytest path/to/test_file.py::test_name  # run a single test
```

Ruff uses its default settings. `.editorconfig` sets `max_line_length` to match ruff's default of 88; keep them in sync.

## Architecture

src layout, package `geoaddr` (built with `uv_build`):

- `main.py`: FastAPI app; its lifespan opens and closes the psycopg pool in `db.py`. Maps `NotImplementedError` to 501.
- `routes.py`: thin endpoints (`/health`, `/geocode`, `/reverse`, `/match`) that get a connection via the `get_conn` dependency and call `services.py`.
- `services.py`: the query logic. Functions take a psycopg `Connection` so they work from the API, CLI, or tests.
- `normalize.py`: pure-Python address standardizing, no database.
- `config.py`: reads `POSTGRES_*` from the environment, falling back to `.env` (see `env-template`).
- `cli.py`: `geoaddr migrate` applies `sql/NNN_*.sql` in order, tracked in a `schema_migrations` table. `geoaddr load` is a stub.
- Plain SQL with psycopg 3, no ORM. Migrations are numbered SQL files, not Alembic.

Tests in `tests/` don't touch the database yet: route tests override `get_conn` and use `TestClient` without a `with` block so the lifespan doesn't open the real pool. Database tests will need their own fixture (pytest-django is gone).

## Claude Rules
- Never read .env files
- Always honor the .gitignore file.
- Never guess at answers.  If you don't know just say you don't know.
