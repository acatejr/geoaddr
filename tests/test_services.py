import pytest
from geoaddr.services import geocode, reverse_geocode
from geoaddr.schemas import Point, AddressResult


@pytest.mark.states("NH", "MA", "AZ")
def test_geocode(conn):
    """Check that geocoding finds real addresses and rejects nonsense.

    Geocoding turns a street address into coordinates. This test gives the
    geocode function four inputs and checks how many matches come back for each:

    - Three real addresses, one in each state loaded so far (New Hampshire,
      Massachusetts, and Arizona). Each should return exactly one match.
    - A line of nonsense words. It should return no matches at all.

    The test runs against the real PostgreSQL database, so the database has to
    be running and the TIGER address data for those three states has to be
    loaded. Run it with "make test".

    What it doesn't check: where the matches are. A match in the wrong place
    would still pass, as long as exactly one came back. It also doesn't check
    the rating, the geocoder's measure of how confident it is in a match.
    """
    location = geocode(conn, "105 Pleasant St, Concord, NH 03301", limit=1)
    assert len(location) == 1

    location = geocode(conn, "23 Limerick St, Gardner, MA 01440", limit=1)
    assert len(location) == 1

    location = geocode(conn, "255 W Alameda St, Tucson, AZ 85701", limit=1)
    assert len(location) == 1

    location = geocode(conn, "gibber jabber jibber jabber", limit=1)
    assert len(location) == 0


@pytest.mark.states("AZ")
def test_reverse_geocode(conn):
    """Check that reverse geocoding turns a point into an address.

    Reverse geocoding is geocoding backwards: it takes coordinates and returns
    the nearest street address. This test gives the reverse geocode function one
    point in downtown Tucson, Arizona, and checks that exactly one address comes
    back and that the address isn't empty.

    The point is where the geocoder places 255 W Alameda St, Tucson, AZ 85701
    (Tucson City Hall). It isn't a surveyed location. The geocoder estimates
    where a house number falls along its block, then sets the point about 10
    meters back from the street, on the correct side.

    The answer currently comes back as 253 W Alameda St, not 255. That's
    expected. The TIGER data the geocoder uses doesn't record where each
    building is, only the range of house numbers on each block (101 to 299
    here). So reverse geocoding can only estimate the number, and it can be off
    by a house or two.

    The test runs against the real PostgreSQL database, so the database has to
    be running and the Arizona TIGER data has to be loaded. Run it with
    "make test".

    What it doesn't check: what the address says. Any non-empty address would
    pass, even one on the wrong street or in the wrong city.
    """
    # Test known address: 255 W Alameda St, Tucson, AZ 85701 (City Hall)
    point = Point(latitude=32.22299446498415, longitude=-110.97502145854733)
    location = reverse_geocode(conn, point, 1)
    assert len(location) == 1
    address = location[0].address
    assert address is not None and address != ""


@pytest.mark.states("AZ")
def test_reverse_geocode_no_results(conn):
    """Check that reverse geocoding returns no results for a point in the ocean.

    Reverse geocoding is geocoding backwards: it takes coordinates and returns
    the nearest street address. This test gives the reverse geocode function one
    point in the Pacific Ocean, far from any land, and checks that no addresses
    come back.

    The test runs against the real PostgreSQL database, so the database has to
    be running and the TIGER data has to be loaded. Run it with "make test".
    """
    # Open Pacific Ocean, outside every US state, so there's no street nearby
    point = Point(latitude=0.0, longitude=-160.0)
    location = reverse_geocode(conn, point, 1)
    assert len(location) == 0


@pytest.mark.states("AZ")
def test_reverse_geocode_check_side_of_street(conn):
    """Check that reverse geocoding returns the correct side of the street."""

    # Test known address: 255 W Alameda St, Tucson, AZ 85701 (City Hall)
    point = Point(latitude=32.22299446498415, longitude=-110.97502145854733)
    location = reverse_geocode(conn, point, 1)
    assert len(location) == 1
    address = location[0].address
    assert address is not None and address != ""

    sql = """
    SELECT (i).address, (o).address, (i).predirabbrev, (o).predirabbrev,
        (i).streetname, (o).streetname, (i).streettypeabbrev,
        (o).streettypeabbrev, (i).location, (o).location,
        (i).stateabbrev, (o).stateabbrev, (i).zip, (o).zip
    FROM normalize_address(%(input)s) AS i, normalize_address(%(output)s) AS o
    """

    with conn.cursor() as cur:
        cur.execute(
            sql,
            {"input": "255 W Alameda St, Tucson, AZ 85701", "output": address},
        )
        in_num, out_num, *pairs = cur.fetchone()
        assert out_num % 2 == in_num % 2  # same parity means same side of street


def test_reverse_geocode_limit(conn):
    """Check that reverse geocoding returns the correct number of results."""

    # Test known address: 255 W Alameda St, Tucson, AZ 85701 (City Hall)
    point = Point(latitude=32.22299446498415, longitude=-110.97502145854733)
    location = reverse_geocode(conn, point, 1)
    assert len(location) == 1

    # Near the corner of W Alameda St and N Main Ave, Tucson: two streets close by
    point = Point(latitude=32.223047, longitude=-110.975352)

    location = reverse_geocode(conn, point, 3)
    assert len(location) == 2          # only two streets nearby, even though 3 allowed

    location = reverse_geocode(conn, point, 1)
    assert len(location) == 1          # the limit cuts it down to one


@pytest.mark.states("AZ")
def test_reverse_geocode_intersection(conn):
    """Check that a point near a corner gets an address on one of its streets.

    Near the corner of two streets, both are about the same distance away, so
    the geocoder could reasonably pick either one. The test only checks that
    the address it returns is on one of the two streets and in the right city,
    state, and ZIP. It doesn't check which street, or the house number.
    """
    # Near the corner of W Alameda St and N Main Ave, Tucson
    point = Point(latitude=32.223047, longitude=-110.975352)
    location = reverse_geocode(conn, point, 1)
    assert len(location) == 1

    sql = """
    SELECT (a).streetname, (a).location, (a).stateabbrev, (a).zip
    FROM normalize_address(%s) AS a
    """
    with conn.cursor() as cur:
        cur.execute(sql, (location[0].address,))
        street, city, state, zip_code = cur.fetchone()
        print(f"Reverse geocode returned: {street}, {city}, {state} {zip_code}")

    assert street in {"Alameda", "Main"}
    assert (city, state, zip_code) == ("Tucson", "AZ", "85701")



# One row per known address: (address, latitude, longitude).
# TODO: add more known addresses, ideally in each loaded state.
KNOWN_ADDRESSES = [
    ("255 W Alameda St, Tucson, AZ 85701", 32.22299446498415, -110.97502145854733),
    ("1200 E University Blvd, Tucson, AZ 85721", 32.2323287, -110.9544061)
]


@pytest.mark.states("AZ")
@pytest.mark.parametrize("address, latitude, longitude", KNOWN_ADDRESSES)
def test_reverse_geocode_known_addresses(conn, address, latitude, longitude):
    """Check that each known point reverse geocodes to an address.

    KNOWN_ADDRESSES lists points whose address is known. The test reverse
    geocodes each point, checks that exactly one address comes back, and prints
    it next to the point so it can be compared with the known address by eye
    (run with -s to see the output).

    The test runs against the real PostgreSQL database, so the database has to
    be running and the TIGER data for each state in KNOWN_ADDRESSES has to be
    loaded. Run it with "make test".

    What it doesn't check yet: whether the address returned matches the known
    one. Planned checks:
    - direction, street, type, city, state, and ZIP match exactly
    - the house number is within a few of the known one, on the same side
    - the returned point is within about 25 meters of the input point
    """

    for address, latitude, longitude in KNOWN_ADDRESSES:
        point = Point(latitude=latitude, longitude=longitude)
        location = reverse_geocode(conn, point, 1)
        assert len(location) == 1
