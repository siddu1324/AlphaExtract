import logging

from fastapi.testclient import TestClient

from app.main import create_app


def create_client() -> TestClient:
    return TestClient(create_app())


def test_resource_not_found_returns_structured_error_envelope() -> None:
    client = create_client()

    response = client.get("/api/v1/companies/company_missing")
    payload = response.json()

    assert response.status_code == 404
    assert response.headers["x-request-id"] == payload["requestId"]
    assert payload["error"] == "Resource not found"
    assert payload["details"] == "Company 'company_missing' was not found."
    assert payload["status"] == 404
    assert payload["source"] == "alphaextract-live-api"
    assert payload["upstreamPath"] == "/api/v1/companies/company_missing"
    assert payload["upstreamStatus"] == 404
    assert "seeded" in payload["recoveryHint"]
    assert payload["environment"] == "local"
    assert payload["timestamp"]


def test_validation_error_returns_structured_error_envelope() -> None:
    client = create_client()

    response = client.post(
        "/api/v1/companies",
        json={
            "name": "Broken Payload Inc.",
        },
    )
    payload = response.json()

    assert response.status_code == 422
    assert response.headers["x-request-id"] == payload["requestId"]
    assert payload["error"] == "Request validation failed"
    assert payload["details"] == "Request payload did not satisfy the API contract."
    assert payload["status"] == 422
    assert payload["source"] == "alphaextract-live-api"
    assert payload["upstreamPath"] == "/api/v1/companies"
    assert payload["upstreamStatus"] == 422
    assert "validationErrors" in payload
    assert payload["validationErrors"][0]["field"] == "body.ticker"
    assert payload["validationErrors"][0]["message"]


def test_request_middleware_logs_structured_completion_event(caplog) -> None:
    client = create_client()

    with caplog.at_level(logging.INFO, logger="alphaextract.api"):
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    completion_record = next(
        record for record in caplog.records if record.message == "request.completed"
    )
    assert completion_record.request_id == response.headers["x-request-id"]
    assert completion_record.method == "GET"
    assert completion_record.path == "/api/v1/health"
    assert completion_record.status_code == 200
    assert completion_record.duration_ms >= 0
