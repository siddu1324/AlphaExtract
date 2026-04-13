from functools import lru_cache
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "alphaextract-live-api"
    app_version: str = "0.1.0"
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    app_env: str = "local"
    cors_origins: Annotated[list[str], NoDecode] = [
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ]
    ingestion_adapter_mode: str = "mock"
    claim_extraction_provider_mode: str = "mock"
    graph_store_mode: str = "mock"
    gemini_project_id: str | None = None
    gemini_location: str = "us-central1"
    gemini_model: str = "gemini-2.5-pro"
    neo4j_uri: str | None = None
    neo4j_username: str | None = None
    neo4j_password: str | None = None
    neo4j_database: str = "neo4j"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("claim_extraction_provider_mode", mode="before")
    @classmethod
    def normalize_claim_extraction_provider_mode(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized in {"stub-real", "gemini-stub"}:
            return "gemini"
        return normalized

    @field_validator("graph_store_mode", mode="before")
    @classmethod
    def normalize_graph_store_mode(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized in {"stub-real", "neo4j-stub"}:
            return "neo4j"
        return normalized


@lru_cache
def get_settings() -> Settings:
    return Settings()
