from datetime import UTC, datetime

import pytest

from app.adapters.claim_extraction.registry import build_claim_extraction_provider
from app.core.config import Settings
from app.domain.models import Company, NarrativeSide, SourceItem, SourceType
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
from app.schemas.claims import ClaimExtractionRequest
from app.services.claim_service import ClaimService
from app.services.errors import ProviderConfigurationError


def build_company() -> Company:
    return Company(
        company_id="company_nvda",
        ticker="NVDA",
        name="NVIDIA Corporation",
        sector="Semiconductors",
        primary_exchange="NASDAQ",
        fiscal_calendar="JAN",
    )


def build_source_item() -> SourceItem:
    return SourceItem(
        source_item_id="source_custom_transcript",
        company_id="company_nvda",
        source_type=SourceType.EARNINGS_TRANSCRIPT,
        title="NVIDIA FY2026 Q2 Earnings Call Transcript",
        published_at=datetime(2026, 4, 11, 18, 0, tzinfo=UTC),
        quarter="FY2026-Q2",
        source_label="Management transcript",
        external_id="NVDA-FY2026Q2-CALL",
        narrative_side=NarrativeSide.MANAGEMENT,
        content=(
            "AI demand remains strong across hyperscalers. "
            "Gross margin may decline because packaging costs remain elevated."
        ),
        metadata={"speakers": ["Chief Executive Officer"]},
    )


def test_claim_service_extracts_and_persists_claims_for_source_item() -> None:
    company = build_company()
    source_item = build_source_item()
    service = ClaimService(
        company_repository=InMemoryCompanyRepository([company]),
        source_item_repository=InMemorySourceItemRepository([source_item]),
        claim_repository=InMemoryClaimRepository([]),
        extraction_provider=build_claim_extraction_provider(),
    )

    extracted_claims = service.extract_claims(
        ClaimExtractionRequest(
            company_id="company_nvda",
            source_item_id="source_custom_transcript",
        )
    )
    listed_claims = service.list_claims("company_nvda")

    assert len(extracted_claims) == 2
    assert len(listed_claims) == 2
    assert {claim.source_item_id for claim in listed_claims} == {"source_custom_transcript"}
    assert listed_claims[0].claim_id.startswith("claim_source_custom_transcript_")


def test_claim_service_surfaces_provider_configuration_errors_for_gemini_mode() -> None:
    company = build_company()
    source_item = build_source_item()
    service = ClaimService(
        company_repository=InMemoryCompanyRepository([company]),
        source_item_repository=InMemorySourceItemRepository([source_item]),
        claim_repository=InMemoryClaimRepository([]),
        extraction_provider=build_claim_extraction_provider(
            mode="gemini",
            settings=Settings(_env_file=None, claim_extraction_provider_mode="gemini"),
        ),
    )

    with pytest.raises(ProviderConfigurationError, match="GEMINI_PROJECT_ID"):
        service.extract_claims(
            ClaimExtractionRequest(
                company_id="company_nvda",
                source_item_id="source_custom_transcript",
            )
        )
