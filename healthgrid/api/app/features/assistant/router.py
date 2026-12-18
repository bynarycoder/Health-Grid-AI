"""Assistant endpoint: retrieve first, phrase second."""
from fastapi import APIRouter, Query as QueryParam

from ...core.config import get_settings
from .provider import build_provider

router = APIRouter(prefix="/api/v1", tags=["assistant"])


@router.get("/assistant/ask")
def ask(q: str, lat: float | None = QueryParam(None), lng: float | None = QueryParam(None),
        lang: str = QueryParam("en")):
    provider = build_provider(get_settings().llm_provider)

    facts: list[dict] = []      # TODO(Bashir): same query as /facilities, limited to 5 rows

    answer = provider.answer(q, facts, lang)
    return {
        "answer": answer.text,
        "facilityIds": answer.facility_ids,
        "notRecorded": answer.not_recorded,
        "provider": answer.provider,
        "lang": lang,
    }
