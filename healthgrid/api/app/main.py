"""App assembly: routers in, no business logic."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import get_settings
from .features.assistant.router import router as assistant_router
from .features.facilities.router import router as facilities_router

settings = get_settings()

app = FastAPI(title="HealthGrid AI", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["content-type"],
)

app.include_router(facilities_router)
app.include_router(assistant_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "provider": settings.llm_provider}
