from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app


def test_settings_parse_plain_string_cors_origins(monkeypatch) -> None:
    monkeypatch.setenv(
        "CORS_ORIGINS",
        "http://127.0.0.1:3000,http://localhost:3000",
    )

    settings = Settings(_env_file=None)

    assert settings.cors_origins == [
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ]


def test_settings_default_cors_origins_allow_localhost_and_loopback() -> None:
    settings = Settings(_env_file=None)

    assert settings.cors_origins == [
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ]


def test_health_endpoint_returns_expected_payload() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    assert response.headers["x-request-id"]
    assert response.json() == {
        "status": "ok",
        "service": "alphaextract-live-api",
        "version": "0.1.0",
        "environment": "local",
    }
