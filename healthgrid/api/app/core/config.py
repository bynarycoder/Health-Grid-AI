"""Configuration, read once."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql://localhost/healthgrid"   # dev default; real value comes from env
    # "template" needs no network and no provider approval. Everything else is opt-in.
    llm_provider: str = "template"
    cors_origins: str = "http://localhost:3000"
    pilot_lgas: str = "Yola North,Yola South"
    max_radius_km: float = 50.0
    max_limit: int = 100

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()
