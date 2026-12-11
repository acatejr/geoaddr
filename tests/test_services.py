import pytest
from geoaddr.services import geocode, reverse_geocode
from geoaddr.config import get_settings
import psycopg
from geoaddr.schemas import Point, AddressResult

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

def test_reverse_geocode():

    settings = get_settings()
    with psycopg.connect(settings.conninfo) as conn:

        addr_result = geocode(conn, "255 West Alameda Street, Tucson, AZ 85701", limit=1)
        assert len(addr_result) == 1
        address = addr_result[0]
        point = Point(latitude=address.latitude, longitude=address.longitude)

        location = reverse_geocode(conn, point, 1)
        assert len(location) == 1
        assert type(location) == list
        assert type(location[0]) == AddressResult
