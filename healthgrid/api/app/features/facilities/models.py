"""The facility as the domain understands it.

Every field we may not know is Optional. Unknown data is None, never a default,
because the interface must be able to say "not recorded" instead of guessing.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Facility:
    id: str
    name: str
    kind: str
    ownership: str
    lga: str
    state: str
    lat: float
    lng: float
    distance_km: float | None = None
    name_local: str | None = None
    ward: str | None = None
    phone: str | None = None
    open_now: bool | None = None
    closes_at: str | None = None
    services: list[str] = field(default_factory=list)
    fee_policy: str = "unknown"
    verification_state: str = "unverified"
    last_verified_at: str | None = None
    needs_reverification: bool = True
