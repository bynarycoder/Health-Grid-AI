"""App assembly: routers in, static files on, no business logic."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .core.config import get_settings
from .core.db import init_db
from .features.auth.router import router as auth_router
from .features.lists.router import router as lists_router
from .features.tasks.router import router as tasks_router

settings = get_settings()
init_db()

app = FastAPI(title="ATF Warm-Up: To-Do List", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["content-type"],
)

app.include_router(auth_router)
app.include_router(lists_router)
app.include_router(tasks_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.mount("/src", StaticFiles(directory=settings.web_dir / "src"), name="src")
app.mount("/static", StaticFiles(directory=settings.web_dir), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(settings.web_dir / "index.html")
