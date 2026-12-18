"""HTTP layer: parse, call the service, serialise. No rules live here."""
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query as QueryParam

from . import repository
from .schemas import FacilityListOut, FacilityOut, ServiceOut
from .service import InvalidQuery, annotate_distance, validate

router = APIRouter(prefix="/api/v1", tags=["facilities"])

ATTRIBUTION = [
    "GRID3 NGA Health Facilities v4.0 (CIESIN, Columbia University, CC BY 4.0)",
    "© OpenStreetMap contributors (ODbL 1.0)",
]


def _fail(code: str, message: str, status: int = 422) -> HTTPException:
    return HTTPException(status, detail={"error": {"code": code, "message": message}})


@router.get("/facilities", response_model=FacilityListOut)
def list_facilities(
    lat: float | None = QueryParam(None),
    lng: float | None = QueryParam(None),
    radiusKm: float = QueryParam(10.0),
    service: list[str] | None = QueryParam(None),
    type: list[str] | None = QueryParam(None),
    verifiedOnly: bool = QueryParam(False),
    limit: int = QueryParam(20),
    offset: int = QueryParam(0),
):
    try:
        query = validate(lat, lng, radiusKm, limit)
    except InvalidQuery as exc:
        raise _fail(exc.code, exc.message)

    query.services, query.kinds, query.verified_only = service, type, verifiedOnly
    rows = annotate_distance(repository.search(query), lat, lng)

    return FacilityListOut(
        items=[FacilityOut(**r) for r in rows],
        total=len(rows),
        attribution=ATTRIBUTION,
        generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


@router.get("/facilities/{facility_id}", response_model=FacilityOut)
def get_facility(facility_id: str):
    row = repository.get(facility_id)
    if row is None:
        raise _fail("unknown_facility", "No facility with that id.", status=404)
    return FacilityOut(**row)


@router.get("/services", response_model=list[ServiceOut])
def list_services(lang: str = QueryParam("en")):
    counts = repository.count_by_service()
    return [ServiceOut(code=code, label=None, icon="", availableFacilities=counts.get(code, 0))
            for code in _SERVICE_CODES]


_SERVICE_CODES = ["immunisation", "antenatal", "delivery", "malaria", "family_planning",
                  "nutrition", "tb_hiv", "pharmacy", "lab"]
