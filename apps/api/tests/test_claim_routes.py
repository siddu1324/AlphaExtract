from fastapi.testclient import TestClient

from app.adapters.claim_extraction.registry import build_claim_extraction_provider
from app.core.config import Settings
from app.dependencies import get_claim_service
from app.main import create_app
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
from app.services.claim_service import ClaimService
from tests.test_claim_extraction_adapters import build_company, build_source_item


def create_client() -> TestClient:
    return TestClient(create_app())


def test_claim_extraction_route_persists_claims_for_ingested_source_item() -> None:
    client = create_client()

    initial_claims_response = client.get("/api/v1/claims/company_nvda")
    assert initial_claims_response.status_code == 200
    initial_count = len(initial_claims_response.json()["claims"])
    assert initial_count == 2

    ingestion_response = client.post(
        "/api/v1/ingestion/transcript",
        json={
            "company_id": "company_nvda",
            "title": "NVIDIA FY2026 Q2 Earnings Call Transcript",
            "quarter": "FY2026-Q2",
            "content": (
                "AI demand remains strong across hyperscalers. "
                "Gross margin may decline because packaging costs remain elevated."
            ),
        },
    )
    assert ingestion_response.status_code == 202
    source_item_id = ingestion_response.json()["job"]["source_item_id"]

    extract_response = client.post(
        "/api/v1/claims/extract",
        json={
            "company_id": "company_nvda",
            "source_item_id": source_item_id,
        },
    )

    assert extract_response.status_code == 200
    extracted_claims = extract_response.json()["claims"]
    assert len(extracted_claims) == 2
    assert {claim["source_item_id"] for claim in extracted_claims} == {source_item_id}
    assert extracted_claims[0]["evidence"][0]["source_item_id"] == source_item_id

    final_claims_response = client.get("/api/v1/claims/company_nvda")
    assert final_claims_response.status_code == 200
    final_claims = final_claims_response.json()["claims"]
    assert len(final_claims) == initial_count + len(extracted_claims)


def test_claim_extraction_route_returns_503_when_gemini_provider_is_unavailable() -> None:
    app = create_app()
    company = build_company()
    source_item = build_source_item()
    claim_service = ClaimService(
        company_repository=InMemoryCompanyRepository([company]),
        source_item_repository=InMemorySourceItemRepository([source_item]),
        claim_repository=InMemoryClaimRepository([]),
        extraction_provider=build_claim_extraction_provider(
            mode="gemini",
            settings=Settings(_env_file=None, claim_extraction_provider_mode="gemini"),
        ),
    )

    app.dependency_overrides[get_claim_service] = lambda: claim_service
    client = TestClient(app)

    response = client.post(
        "/api/v1/claims/extract",
        json={
            "company_id": "company_nvda",
            "source_item_id": "source_custom_transcript",
        },
    )

    assert response.status_code == 503
    payload = response.json()
    assert payload["error"] == "Provider unavailable"
    assert "GEMINI_PROJECT_ID" in payload["details"]
    assert payload["status"] == 503
    assert payload["upstreamPath"] == "/api/v1/claims/extract"
