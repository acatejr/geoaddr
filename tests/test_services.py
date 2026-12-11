import pytest
from geoaddr.services import geocode
from geoaddr.config import get_settings
import psycopg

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
