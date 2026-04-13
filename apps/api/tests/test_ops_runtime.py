from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app


def create_client() -> TestClient:
    get_settings.cache_clear()
    return TestClient(create_app())


def test_runtime_ops_endpoint_returns_operator_diagnostics_snapshot() -> None:
    client = create_client()

    response = client.get("/api/v1/ops/runtime")

    assert response.status_code == 200
    assert response.headers["x-request-id"]
    payload = response.json()
    assert payload == {
        "service": "alphaextract-live-api",
        "version": "0.1.0",
        "environment": "local",
        "adapter_modes": {
            "ingestion": "mock",
            "claim_extraction": "mock",
            "graph_store": "mock",
        },
        "provider_readiness": {
            "gemini": {
                "enabled": False,
                "configured": False,
                "required_env_vars": ["GEMINI_PROJECT_ID"],
            },
            "neo4j": {
                "enabled": False,
                "configured": False,
                "required_env_vars": [
                    "NEO4J_URI",
                    "NEO4J_USERNAME",
                    "NEO4J_PASSWORD",
                ],
            },
        },
        "request_correlation": {
            "header_name": "X-Request-ID",
            "log_event": "request.completed",
        },
        "allowed_web_origins": [
            "http://127.0.0.1:3000",
            "http://localhost:3000",
        ],
    }


def test_runtime_ops_endpoint_reflects_enabled_provider_modes(monkeypatch) -> None:
    monkeypatch.setenv("CLAIM_EXTRACTION_PROVIDER_MODE", "gemini")
    monkeypatch.setenv("GEMINI_PROJECT_ID", "alphaextract-dev")
    monkeypatch.setenv("GRAPH_STORE_MODE", "neo4j")
    monkeypatch.setenv("NEO4J_URI", "bolt://localhost:7687")
    monkeypatch.setenv("NEO4J_USERNAME", "neo4j")
    monkeypatch.setenv("NEO4J_PASSWORD", "password")

    get_settings.cache_clear()
    app = create_app()
    client = TestClient(app)

    response = client.get("/api/v1/ops/runtime")

    assert response.status_code == 200
    payload = response.json()
    assert payload["adapter_modes"]["claim_extraction"] == "gemini"
    assert payload["adapter_modes"]["graph_store"] == "neo4j"
    assert payload["provider_readiness"]["gemini"] == {
        "enabled": True,
        "configured": True,
        "required_env_vars": ["GEMINI_PROJECT_ID"],
    }
    assert payload["provider_readiness"]["neo4j"] == {
        "enabled": True,
        "configured": True,
        "required_env_vars": [
            "NEO4J_URI",
            "NEO4J_USERNAME",
            "NEO4J_PASSWORD",
        ],
    }
