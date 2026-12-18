"""Business rules: validation, distance, ordering. No HTTP, no SQL."""
from math import asin, cos, radians, sin, sqrt

from ...core.config import get_settings
from .repository import Query

KM_PER_DEGREE = 111.32
NIGERIA = (4.0, 2.5, 14.5, 15.5)      # lat_min, lng_min, lat_max, lng_max


class InvalidQuery(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = radians(lat1), radians(lat2)
    dp, dl = radians(lat2 - lat1), radians(lng2 - lng1)
    a = sin(dp / 2) ** 2 + cos(p1) * cos(p2) * sin(dl / 2) ** 2
    return 2 * r * asin(sqrt(a))


def validate(lat: float | None, lng: float | None, radius_km: float, limit: int) -> Query:
    settings = get_settings()
    if (lat is None) != (lng is None):
        raise InvalidQuery("invalid_coordinates", "lat and lng must be supplied together.")
    if lat is not None:
        lat_min, lng_min, lat_max, lng_max = NIGERIA
        if not (lat_min <= lat <= lat_max and lng_min <= lng <= lng_max):
            raise InvalidQuery("invalid_coordinates", "Coordinates are outside Nigeria.")
    if not (0 < radius_km <= settings.max_radius_km):
        raise InvalidQuery("invalid_radius", f"radiusKm must be between 0 and {settings.max_radius_km}.")
    if not (1 <= limit <= settings.max_limit):
        raise InvalidQuery("invalid_limit", f"limit must be between 1 and {settings.max_limit}.")
    return Query(lat=lat, lng=lng, radius_km=radius_km, limit=limit)


def annotate_distance(rows: list[dict], lat: float | None, lng: float | None) -> list[dict]:
    """Attach distanceKm when both ends are known. None means we cannot say, not zero."""
    for row in rows:
        if lat is None or lng is None or row.get("lat") is None or row.get("lng") is None:
            row["distanceKm"] = None
        else:
            row["distanceKm"] = round(haversine_km(lat, lng, row["lat"], row["lng"]), 2)
    return sorted(rows, key=lambda r: (r["distanceKm"] is None, r["distanceKm"] or 0))
