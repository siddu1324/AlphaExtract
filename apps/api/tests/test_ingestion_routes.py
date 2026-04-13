from fastapi.testclient import TestClient

from app.main import create_app


def create_client() -> TestClient:
    return TestClient(create_app())


def test_source_items_endpoint_returns_seeded_and_ingested_items() -> None:
    client = create_client()

    initial_response = client.get("/api/v1/ingestion/source-items/company_nvda")
    assert initial_response.status_code == 200
    initial_count = len(initial_response.json()["source_items"])
    assert initial_count == 2

    create_response = client.post(
        "/api/v1/ingestion/transcript",
        json={
            "company_id": "company_nvda",
            "title": "NVIDIA FY2026 Q2 Earnings Call Transcript",
            "quarter": "FY2026-Q2",
            "content": "Management highlighted hyperscaler demand and packaging constraints.",
        },
    )

    assert create_response.status_code == 202
    assert create_response.json()["job"]["adapter_name"] == "mock-transcript"

    after_response = client.get("/api/v1/ingestion/source-items/company_nvda")
    assert after_response.status_code == 200
    source_items = after_response.json()["source_items"]
    assert len(source_items) == initial_count + 1
    assert source_items[-1]["title"] == "NVIDIA FY2026 Q2 Earnings Call Transcript"
    assert source_items[-1]["metadata"]["adapter"] == "mock-transcript"
