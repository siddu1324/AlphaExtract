from fastapi.testclient import TestClient

from app.main import create_app


def create_client() -> TestClient:
    return TestClient(create_app())


def test_live_route_returns_seeded_simulation_snapshot() -> None:
    client = create_client()

    response = client.get("/api/v1/live/company_nvda")

    assert response.status_code == 200
    payload = response.json()

    assert payload["company"]["company_id"] == "company_nvda"
    assert payload["session"]["status"] == "simulated_live"
    assert payload["session"]["quarter"] == "FY2026-Q1"
    assert payload["session"]["event_count"] == len(payload["events"])
    assert [event["event_type"] for event in payload["events"]] == [
        "transcript_chunk",
        "claim",
        "claim",
        "contradiction",
        "tone_signal",
        "qa_hotspot",
    ]
    assert [event["event_time_ms"] for event in payload["events"]] == sorted(
        event["event_time_ms"] for event in payload["events"]
    )
    assert len(payload["claims"]) == 2
    assert len(payload["contradictions"]) == 1
    assert len(payload["tone_events"]) == 1
    assert len(payload["qa_hotspots"]) == 1

