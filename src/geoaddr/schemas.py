"""Data types shared by the services and the API.

Pydantic models, so FastAPI can validate them and document them.
"""

from pydantic import BaseModel, Field


class Point(BaseModel):
    """A location in WGS 84 (EPSG:4326) degrees."""

    longitude: float = Field(ge=-180, le=180)
    latitude: float = Field(ge=-90, le=90)


class AddressResult(BaseModel):
    """An address and its location."""

    address: str
    longitude: float
    latitude: float
    # From the TIGER geocoder: 0 is an exact match; higher numbers mean less
    # confidence. None when the result didn't come from geocoding.
    rating: int | None = None
