from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.dependencies import get_contradiction_service, get_narrative_drift_service
from app.domain.models import (
    Claim,
    ClaimPolarity,
    Company,
    ConfidenceLanguage,
    EvidenceRef,
    NarrativeSide,
    SourceItem,
    SourceType,
)
from app.main import create_app
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
from app.services.contradiction_service import ContradictionService
from app.services.narrative_drift_service import NarrativeDriftService


def build_company() -> Company:
    return Company(
        company_id="company_nvda",
        ticker="NVDA",
        name="NVIDIA Corporation",
        sector="Semiconductors",
        primary_exchange="NASDAQ",
        fiscal_calendar="JAN",
    )


def build_source_item(
    source_item_id: str,
    quarter: str,
    source_type: SourceType,
    narrative_side: NarrativeSide,
) -> SourceItem:
    return SourceItem(
        source_item_id=source_item_id,
        company_id="company_nvda",
        source_type=source_type,
        title=f"NVIDIA {quarter} source",
        published_at=datetime(2026, 4, 11, 18, 0, tzinfo=UTC),
        quarter=quarter,
        source_label="Source",
        external_id=f"NVDA-{quarter}-{source_item_id}",
        narrative_side=narrative_side,
        content="Narrative content",
        metadata={},
    )


def build_claim(
    claim_id: str,
    source_item_id: str,
    quarter: str,
    topic: str,
    polarity: ClaimPolarity,
    confidence_language: ConfidenceLanguage,
    statement: str,
    specificity_score: float = 0.74,
) -> Claim:
    return Claim(
        claim_id=claim_id,
        company_id="company_nvda",
        source_item_id=source_item_id,
        quarter=quarter,
        topic=topic,
        statement=statement,
        polarity=polarity,
        confidence_language=confidence_language,
        importance_score=0.88,
        specificity_score=specificity_score,
        evidence=[
            EvidenceRef(
                evidence_id=f"evidence_{claim_id}",
                source_item_id=source_item_id,
                quote=statement,
            )
        ],
        extracted_at=datetime(2026, 4, 11, 18, 5, tzinfo=UTC),
    )


def create_client() -> TestClient:
    company = build_company()
    source_items = [
        build_source_item(
            "source_q1_mgmt",
            "FY2026-Q1",
            SourceType.EARNINGS_TRANSCRIPT,
            NarrativeSide.MANAGEMENT,
        ),
        build_source_item(
            "source_q2_mgmt",
            "FY2026-Q2",
            SourceType.EARNINGS_TRANSCRIPT,
            NarrativeSide.MANAGEMENT,
        ),
        build_source_item(
            "source_q2_filing",
            "FY2026-Q2",
            SourceType.SEC_FILING,
            NarrativeSide.REGULATORY,
        ),
        build_source_item(
            "source_q2_social",
            "FY2026-Q2",
            SourceType.SOCIAL_MEDIA,
            NarrativeSide.MARKET,
        ),
    ]
    claims = [
        build_claim(
            "claim_q1_ai",
            "source_q1_mgmt",
            "FY2026-Q1",
            "AI demand",
            ClaimPolarity.POSITIVE,
            ConfidenceLanguage.ASSERTIVE,
            "AI demand remained strong throughout the quarter.",
            specificity_score=0.46,
        ),
        build_claim(
            "claim_q2_ai",
            "source_q2_mgmt",
            "FY2026-Q2",
            "AI demand",
            ClaimPolarity.NEGATIVE,
            ConfidenceLanguage.QUALIFIED,
            "AI demand may slow in enterprise workloads next quarter.",
            specificity_score=0.79,
        ),
        build_claim(
            "claim_q2_supply_mgmt",
            "source_q2_mgmt",
            "FY2026-Q2",
            "Supply constraints",
            ClaimPolarity.POSITIVE,
            ConfidenceLanguage.ASSERTIVE,
            "Supply constraints are easing faster than expected.",
        ),
        build_claim(
            "claim_q2_supply_filing",
            "source_q2_filing",
            "FY2026-Q2",
            "Supply constraints",
            ClaimPolarity.NEGATIVE,
            ConfidenceLanguage.QUALIFIED,
            "Packaging constraints may continue to pressure lead times.",
        ),
        build_claim(
            "claim_q2_margin_mgmt",
            "source_q2_mgmt",
            "FY2026-Q2",
            "Gross margin",
            ClaimPolarity.POSITIVE,
            ConfidenceLanguage.ASSERTIVE,
            "Gross margin is stabilizing sooner than expected.",
        ),
        build_claim(
            "claim_q2_margin_market",
            "source_q2_social",
            "FY2026-Q2",
            "Gross margin",
            ClaimPolarity.NEGATIVE,
            ConfidenceLanguage.QUALIFIED,
            "The market still expects gross margin pressure to persist.",
        ),
    ]
    company_repository = InMemoryCompanyRepository([company])
    source_item_repository = InMemorySourceItemRepository(source_items)
    claim_repository = InMemoryClaimRepository(claims)
    drift_service = NarrativeDriftService(
        company_repository=company_repository,
        source_item_repository=source_item_repository,
        claim_repository=claim_repository,
    )
    contradiction_service = ContradictionService(
        company_repository=company_repository,
        source_item_repository=source_item_repository,
        claim_repository=claim_repository,
    )

    app = create_app()
    app.dependency_overrides[get_narrative_drift_service] = lambda: drift_service
    app.dependency_overrides[get_contradiction_service] = lambda: contradiction_service
    return TestClient(app)


def test_intelligence_routes_return_drift_and_contradictions() -> None:
    client = create_client()

    drift_response = client.get("/api/v1/drift/company_nvda")
    contradictions_response = client.get("/api/v1/contradictions/company_nvda")

    assert drift_response.status_code == 200
    drift_payload = drift_response.json()
    assert drift_payload["company_id"] == "company_nvda"
    assert {item["topic"] for item in drift_payload["topic_states"]} == {
        "AI demand",
        "Supply constraints",
        "Gross margin",
    }

    assert contradictions_response.status_code == 200
    contradictions_payload = contradictions_response.json()
    assert contradictions_payload["company_id"] == "company_nvda"
    assert {item["contradiction_type"] for item in contradictions_payload["contradictions"]} == {
        "current_vs_prior_statement",
        "current_vs_filing",
        "public_vs_management",
    }
