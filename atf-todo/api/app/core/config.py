"""Configuration, read once. Nothing else touches the environment."""
import os
from functools import lru_cache
from pathlib import Path


class Settings:
    def __init__(self) -> None:
        self.web_dir = Path(__file__).resolve().parents[3] / "web"
        self.db_path = Path(__file__).resolve().parents[2] / "tasks.db"
        self.session_cookie = "hg_session"
        self.cookie_secure = (
            os.getenv("COOKIE_SECURE", "false").strip().lower()
            in {"1", "true", "yes", "on"}
        )
        self.session_days = 7
        self.max_title_len = 120
        self.max_list_name_len = 60
        self.min_password_len = 8


@lru_cache
def get_settings() -> Settings:
    return Settings()
