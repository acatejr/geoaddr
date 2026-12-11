---
layout: post
title: "Geocoding with the TIGER geocoder: first results"
---

GeoAddr can now geocode an address: give it a street address, and it returns
coordinates. Here's how it works and how I'm testing it.

## The database

Everything runs in PostgreSQL in Docker. When the database is first created, it
installs PostGIS and the extensions for geocoding and address matching:

- **postgis_tiger_geocoder** does the geocoding.
- **address_standardizer** and **fuzzystrmatch** help with parsing and comparing
  addresses.
- **pg_trgm** and **unaccent** are installed now for address matching later.

The geocoder needs address data from the Census Bureau's TIGER files, loaded one state
at a time. A script downloads each state's files and loads them, then adds indexes and
updates table statistics. Without that last step, the geocoder is very slow. So far I've
loaded New Hampshire, Massachusetts, and Arizona:

```sh
scripts/load_geocoder_data.sh NH MA AZ
```

## The geocode function

The Python side is a small function. It takes a database connection, so the same code
can run from the API, a command line tool, or a test:

```python
def geocode(conn: Connection, address: str, limit: int = 5):
    """Return candidate locations for an address, best match first."""

    sql = """SELECT
    g.rating, -- 0 is an exact match; higher numbers mean less confidence
    ST_X(g.geomout) AS longitude,
    ST_Y(g.geomout) AS latitude,
    pprint_addy(g.addy) AS normalized_address
    FROM geocode(%s::varchar, %s::integer) AS g
    ORDER BY g.rating;
    """

    with conn.cursor() as cur:
        cur.execute(sql, (address, limit))
        return cur.fetchall()
```

The work happens in the database's `geocode()` function. It returns a rating along with
each match: 0 means an exact match, and higher numbers mean less confidence. The query
also returns the longitude, the latitude, and the address in a standard format.

## Testing

The test connects to the real database and geocodes one address from each state I
loaded. It also checks that nonsense returns nothing:

```python
def test_geocode():
    settings = get_settings()
    with psycopg.connect(settings.conninfo) as conn:
        location = geocode(conn, "105 Pleasant St, Concord, NH 03301", limit=1)
        assert len(location) == 1

        location = geocode(conn, "23 Limerick St, Gardner, MA 01440", limit=1)
        assert len(location) == 1

        location = geocode(conn, "255 W Alameda St, Tucson, AZ 85701", limit=1)
        assert len(location) == 1

        location = geocode(conn, "gibber jabber jibber jabber", limit=1)
        assert len(location) == 0
```

It passes. All three addresses come back with a rating of 0:

| Address | Rating | Longitude | Latitude |
|---|---|---|---|
| 105 Pleasant St, Concord, NH 03301 | 0 | -71.54487 | 43.20033 |
| 23 Limerick St, Gardner, MA 01440 | 0 | -71.99624 | 42.57119 |
| 255 W Alameda St, Tucson, AZ 85701 | 0 | -110.97502 | 32.22299 |

Because this test uses the real database, it only passes once these three states are
loaded. It also only checks that a match came back, not where it is. Checking the
coordinates is next.

## What it can't do yet

In my [first post]({{ site.baseurl }}{% post_url 2026-12-11-why-geoaddr %}), I used three versions of the
Tucson City Hall address. The geocoder handles the clean version. The messiest one,
`255 w. alameda tucson`, returns nothing.

That's what address matching is for, and it's what I'll work on after reverse
geocoding.
