"""Geocoding, reverse geocoding, and matching queries.

Each function takes an open connection so it can be called from the API,
the CLI, or tests without depending on FastAPI.
"""

from psycopg import Connection
from psycopg.rows import class_row

from geoaddr.schemas import AddressResult, Point


def geocode(conn: Connection, address: str, limit: int = 5) -> list[AddressResult]:
    """Return candidate locations for an address, best match first."""

    sql = """SELECT
    g.rating, -- 0 is an exact match; higher numbers mean less confidence
    ST_X(g.geomout) AS longitude,
    ST_Y(g.geomout) AS latitude,
    pprint_addy(g.addy) AS address
    FROM geocode(%s::varchar, %s::integer) AS g
    ORDER BY g.rating;
    """

    with conn.cursor(row_factory=class_row(AddressResult)) as cur:
        cur.execute(sql, (address, limit))
        results = cur.fetchall()

    return results


def reverse_geocode(
    conn: Connection, point: Point, limit: int = 1
) -> list[AddressResult]:
    """Return the addresses nearest to a point, closest first."""

    # reverse_geocode() returns one row of parallel arrays (addresses and their
    # points), so make a row per array position.
    sql = """SELECT
    pprint_addy(r.addy[i]) AS address,
    ST_X(r.intpt[i]) AS longitude,
    ST_Y(r.intpt[i]) AS latitude
    FROM reverse_geocode(ST_SetSRID(ST_MakePoint(%s, %s), 4326)) AS r
    CROSS JOIN LATERAL generate_subscripts(r.addy, 1) AS i
    ORDER BY i
    LIMIT %s;
    """

    with conn.cursor(row_factory=class_row(AddressResult)) as cur:
        cur.execute(sql, (point.longitude, point.latitude, limit))
        results = cur.fetchall()

    return results


def match(conn: Connection, address: str, limit: int = 5) -> list[AddressResult]:
    """Return known addresses similar to a possibly messy or partial address."""
    raise NotImplementedError
