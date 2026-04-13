from datetime import UTC, datetime

from app.adapters.claim_extraction.gemini import (
    GeminiClaimDraft,
    GeminiClaimExtractionProvider,
    GeminiProviderConfig,
)
from app.adapters.claim_extraction.mock import MockClaimExtractionProvider
from app.adapters.claim_extraction.registry import build_claim_extraction_provider
from app.core.config import Settings
from app.domain.models import (
    ClaimPolarity,
    Company,
    ConfidenceLanguage,
    NarrativeSide,
    SourceItem,
    SourceType,
)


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


def test_mock_claim_extraction_provider_returns_structured_claims() -> None:
    provider = MockClaimExtractionProvider()

    claims = provider.extract(build_company(), build_source_item())

    assert len(claims) == 2
    assert claims[0].topic == "AI demand"
    assert claims[0].polarity == ClaimPolarity.POSITIVE
    assert claims[0].confidence_language == ConfidenceLanguage.ASSERTIVE
    assert claims[0].evidence[0].source_item_id == "source_custom_transcript"
    assert claims[0].evidence[0].speaker == "Chief Executive Officer"

    assert claims[1].topic == "Gross margin"
    assert claims[1].polarity == ClaimPolarity.NEGATIVE
    assert claims[1].confidence_language == ConfidenceLanguage.QUALIFIED
    assert claims[1].evidence[0].quote == (
        "Gross margin may decline because packaging costs remain elevated."
    )


class FakeGeminiClaimExtractionClient:
    def extract_claim_drafts(
        self,
        company: Company,
        source_item: SourceItem,
        config: GeminiProviderConfig,
    ) -> list[GeminiClaimDraft]:
        assert company.company_id == "company_nvda"
        assert source_item.source_item_id == "source_custom_transcript"
        assert config.model == "gemini-2.5-pro"
        return [
            GeminiClaimDraft(
                topic="AI demand",
                statement="AI demand remains strong across hyperscalers.",
                polarity=ClaimPolarity.POSITIVE,
                confidence_language=ConfidenceLanguage.ASSERTIVE,
                importance_score=0.84,
                specificity_score=0.72,
                evidence_quote="AI demand remains strong across hyperscalers.",
                speaker="Chief Executive Officer",
            ),
            GeminiClaimDraft(
                topic="Gross margin",
                statement="Gross margin may decline because packaging costs remain elevated.",
                polarity=ClaimPolarity.NEGATIVE,
                confidence_language=ConfidenceLanguage.QUALIFIED,
                importance_score=0.76,
                specificity_score=0.69,
                evidence_quote="Gross margin may decline because packaging costs remain elevated.",
                speaker="Chief Financial Officer",
            ),
        ]


def test_gemini_claim_extraction_provider_maps_structured_client_output_to_domain_claims() -> None:
    provider = GeminiClaimExtractionProvider(client=FakeGeminiClaimExtractionClient())

    claims = provider.extract(build_company(), build_source_item())

    assert len(claims) == 2
    assert claims[0].claim_id == "claim_source_custom_transcript_001"
    assert claims[0].topic == "AI demand"
    assert claims[0].evidence[0].speaker == "Chief Executive Officer"
    assert claims[1].claim_id == "claim_source_custom_transcript_002"
    assert claims[1].topic == "Gross margin"
    assert claims[1].evidence[0].speaker == "Chief Financial Officer"


def test_build_claim_extraction_provider_returns_gemini_provider_with_injected_client() -> None:
    settings = Settings(
        _env_file=None,
        claim_extraction_provider_mode="gemini",
        gemini_project_id="alphaextract-live",
    )

    provider = build_claim_extraction_provider(
        mode=settings.claim_extraction_provider_mode,
        settings=settings,
        client=FakeGeminiClaimExtractionClient(),
    )

    assert isinstance(provider, GeminiClaimExtractionProvider)
    assert provider.provider_name == "gemini-claim-extraction"


def test_settings_normalize_legacy_stub_real_mode_to_gemini() -> None:
    settings = Settings(_env_file=None, claim_extraction_provider_mode="stub-real")

    assert settings.claim_extraction_provider_mode == "gemini"
