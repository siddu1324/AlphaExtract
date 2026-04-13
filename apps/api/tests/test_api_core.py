from fastapi.testclient import TestClient

from app.main import create_app


def create_client() -> TestClient:
    return TestClient(create_app())


def test_auth_me_returns_mock_session_profile() -> None:
    client = create_client()

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    payload = response.json()["session"]
    assert payload["provider"] == "mock-firebase"
    assert payload["user"]["email"] == "analyst@alphaextract.ai"
    assert payload["user"]["role"] == "analyst"


def test_company_crud_flow() -> None:
    client = create_client()

    list_response = client.get("/api/v1/companies")
    assert list_response.status_code == 200
    assert list_response.json()["companies"][0]["ticker"] == "NVDA"

    create_response = client.post(
        "/api/v1/companies",
        json={
            "ticker": "amd",
            "name": "Advanced Micro Devices",
            "sector": "Semiconductors",
            "primary_exchange": "NASDAQ",
            "fiscal_calendar": "DEC",
        },
    )
    assert create_response.status_code == 201
    created_company = create_response.json()
    assert created_company["company_id"] == "company_amd"
    assert created_company["ticker"] == "AMD"

    update_response = client.patch(
        "/api/v1/companies/company_amd",
        json={
            "sector": "High Performance Compute",
            "watchlist_enabled": False,
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["sector"] == "High Performance Compute"
    assert update_response.json()["watchlist_enabled"] is False

    delete_response = client.delete("/api/v1/companies/company_amd")
    assert delete_response.status_code == 204

    get_deleted_response = client.get("/api/v1/companies/company_amd")
    assert get_deleted_response.status_code == 404


def test_watchlist_crud_flow() -> None:
    client = create_client()

    initial_response = client.get("/api/v1/watchlist")
    assert initial_response.status_code == 200
    assert len(initial_response.json()["watchlist"]) == 1

    client.post(
        "/api/v1/companies",
        json={
            "ticker": "msft",
            "name": "Microsoft Corporation",
            "sector": "Platform Software",
            "primary_exchange": "NASDAQ",
            "fiscal_calendar": "JUN",
        },
    )

    create_response = client.post(
        "/api/v1/watchlist",
        json={
            "company_id": "company_msft",
            "monitoring_mode": "pre_earnings",
            "latest_narrative": "Azure AI demand is accelerating into the print.",
            "last_signal_at": "2026-04-11T15:20:00Z",
            "alert_count": 2,
            "drift_band": "emerging",
            "is_pinned": False,
        },
    )
    assert create_response.status_code == 201
    assert create_response.json()["ticker"] == "MSFT"

    update_response = client.patch(
        "/api/v1/watchlist/company_msft",
        json={
            "monitoring_mode": "live_earnings",
            "is_pinned": True,
            "alert_count": 3,
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["monitoring_mode"] == "live_earnings"
    assert update_response.json()["is_pinned"] is True

    delete_response = client.delete("/api/v1/watchlist/company_msft")
    assert delete_response.status_code == 204


def test_ingestion_job_endpoints_queue_jobs() -> None:
    client = create_client()

    transcript_response = client.post(
        "/api/v1/ingestion/transcript",
        json={
            "company_id": "company_nvda",
            "title": "NVIDIA FY2026 Q2 Earnings Call Transcript",
            "quarter": "FY2026-Q2",
            "content": "Transcript excerpt",
        },
    )
    filing_response = client.post(
        "/api/v1/ingestion/filing",
        json={
            "company_id": "company_nvda",
            "title": "NVIDIA FY2026 Q2 10-Q",
            "quarter": "FY2026-Q2",
            "filing_type": "10-Q",
            "content": "Filing excerpt",
        },
    )
    social_response = client.post(
        "/api/v1/ingestion/social",
        json={
            "company_id": "company_nvda",
            "title": "Supply chain chatter",
            "source_label": "X / FinTwit",
            "content": "Investors continue discussing package substrate bottlenecks.",
        },
    )

    assert transcript_response.status_code == 202
    assert filing_response.status_code == 202
    assert social_response.status_code == 202

    jobs_response = client.get("/api/v1/ingestion/jobs")
    assert jobs_response.status_code == 200
    jobs = jobs_response.json()["jobs"]
    assert len(jobs) == 3
    assert jobs[0]["status"] == "queued"
    assert {job["source_type"] for job in jobs} == {
        "earnings_transcript",
        "sec_filing",
        "social_media",
    }


def test_report_endpoints_return_seeded_reports() -> None:
    client = create_client()

    pre_response = client.get("/api/v1/reports/pre-earnings/company_nvda")
    post_response = client.get("/api/v1/reports/post-earnings/company_nvda")

    assert pre_response.status_code == 200
    assert pre_response.json()["report"]["report_type"] == "pre_earnings"
    assert post_response.status_code == 200
    assert post_response.json()["report"]["report_type"] == "post_earnings"
    assert post_response.json()["report"]["section_ids"] == [
        "executive-summary",
        "what-changed",
        "contradictions",
        "qa-hotspots",
        "evidence-appendix",
    ]
