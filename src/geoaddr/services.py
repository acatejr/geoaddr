"""Geocoding, reverse geocoding, and matching queries.

Each function takes an open connection so it can be called from the API,
the CLI, or tests without depending on FastAPI.
"""

from psycopg import Connection

# from geoaddr.schemas import AddressResult, Point


def geocode(conn: Connection, address: str, limit: int = 5) -> list[AddressResult]:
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
        results = cur.fetchall()

    return results


def reverse_geocode(
    conn: Connection, point: Point, limit: int = 1
) -> list[AddressResult]:
    """Return the addresses nearest to a point, closest first."""
    raise NotImplementedError


def match(conn: Connection, address: str, limit: int = 5) -> list[AddressResult]:
    """Return known addresses similar to a possibly messy or partial address."""
    raise NotImplementedError
