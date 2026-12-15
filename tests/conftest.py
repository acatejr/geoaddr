"""Shared fixtures for tests that use the real database."""

import psycopg
import pytest

from geoaddr.config import get_settings


@pytest.fixture(scope="session")
def loaded_states():
    """Connect once and return the states whose TIGER address data is loaded.

    Skips every test that uses it if the database settings are missing or the
    database can't be reached.
    """
    try:
        conninfo = get_settings().conninfo
    except KeyError as e:
        pytest.skip(f"database setting {e} is not set")
    try:
        with psycopg.connect(conninfo, connect_timeout=5) as conn:
            rows = conn.execute(
                """SELECT s.stusps FROM tiger.state AS s
                WHERE EXISTS (SELECT 1 FROM tiger.addr AS a WHERE a.statefp = s.statefp)"""
            ).fetchall()
    except psycopg.OperationalError as e:
        pytest.skip(f"database is not available: {e}")
    return {stusps for (stusps,) in rows}


@pytest.fixture
def conn(request, loaded_states):
    """An open database connection for one test.

    Mark a test with @pytest.mark.states("AZ", ...) to skip it unless the TIGER
    data for those states is loaded.
    """
    marker = request.node.get_closest_marker("states")
    needed = set(marker.args) if marker else set()
    missing = needed - loaded_states
    if missing:
        pytest.skip(f"TIGER data not loaded for {', '.join(sorted(missing))}")
    with psycopg.connect(get_settings().conninfo) as conn:
        yield conn
