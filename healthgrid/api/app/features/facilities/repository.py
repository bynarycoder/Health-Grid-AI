"""Data access for facilities. All SQL lives here, and it reads facility_public.

TODO(Bashir): implement against the schema in healthgrid/schema.sql. The shape
below is what the service layer expects; the view already filters closed records
and exposes distance-ready coordinates.
"""
from dataclasses import dataclass


@dataclass
class Query:
    lat: float | None = None
    lng: float | None = None
    radius_km: float = 10.0
    services: list[str] | None = None
    kinds: list[str] | None = None
    open_now: bool = False
    verified_only: bool = False
    limit: int = 20
    offset: int = 0


def search(query: Query) -> list[dict]:
    """Return rows from facility_public ordered by distance when coordinates are given."""
    return []      # wired in the ingestion + API task


def get(facility_id: str) -> dict | None:
    return None    # wired in the ingestion + API task


def count_by_service() -> dict[str, int]:
    return {}      # powers /services availableFacilities
