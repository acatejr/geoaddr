# GeoAddr

A proof of concept project for geocoding, reverse geocoding, and address matching with PostgreSQL and PostGIS.

> **Status:** scaffold. The API endpoints exist but return 501 until the queries are written.

## Goals

- **Geocoding:** convert an address to coordinates.
- **Reverse geocoding:** find the address nearest to a set of coordinates.
- **Address matching:** match differently written or incomplete addresses to a known address.

## Requirements

- Python 3.15 or later
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL with the PostGIS extension

## Docker

Runs PostgreSQL (PostGIS, TIGER geocoder, and the other geocoding extensions) and a
Python environment, with nothing else to install. Copy `env-template` to `.env` and
set `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` first.

```sh
docker compose up -d --build                  # start
docker compose exec app uv run geoaddr migrate  # create tables
docker compose exec app bash                  # shell in the Python environment

# load geocoding data for one or more states (large download, kept in data/tiger/)
scripts/load_geocoder_data.sh MA

docker compose down                           # stop; add -v to delete the database too
```

## Development without Docker

Copy `env-template` to `.env` and fill in the PostgreSQL connection settings.

```sh
uv sync                                  # install dependencies
uv run geoaddr migrate                   # create extensions and tables
uv run fastapi dev src/geoaddr/main.py   # run the API at http://127.0.0.1:8000/docs
uv run ruff check                        # lint
uv run ruff format                       # format
uv run pytest                            # test
```

