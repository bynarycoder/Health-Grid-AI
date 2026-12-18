"""Wire format. camelCase, matching the TypeScript types one for one."""
from pydantic import BaseModel, Field


class FacilityOut(BaseModel):
    id: str
    name: str
    nameLocal: str | None = None
    kind: str
    ownership: str
    ward: str | None = None
    lga: str
    state: str
    distanceKm: float | None = None
    lat: float
    lng: float
    phone: str | None = None
    openNow: bool | None = None          # None means hours not recorded, never "closed"
    closesAt: str | None = None
    services: list[str] = Field(default_factory=list)
    feePolicy: str = "unknown"
    verificationState: str = "unverified"
    lastVerifiedAt: str | None = None
    needsReverification: bool = True


class FacilityListOut(BaseModel):
    items: list[FacilityOut]
    total: int
    attribution: list[str]
    generatedAt: str


class ServiceOut(BaseModel):
    code: str
    label: str | None = None             # None when the language has no confirmed translation
    icon: str
    availableFacilities: int = 0
