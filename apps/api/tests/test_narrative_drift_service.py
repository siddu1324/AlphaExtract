from datetime import UTC, datetime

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
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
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
    narrative_side: NarrativeSide,
) -> SourceItem:
    return SourceItem(
        source_item_id=source_item_id,
        company_id="company_nvda",
        source_type=SourceType.EARNINGS_TRANSCRIPT,
        title=f"NVIDIA {quarter} earnings call",
        published_at=datetime(2026, 4, 11, 18, 0, tzinfo=UTC),
        quarter=quarter,
        source_label="Management transcript",
        external_id=f"NVDA-{quarter}-{source_item_id}",
        narrative_side=narrative_side,
        content="Narrative content",
        metadata={"speakers": ["Chief Executive Officer"]},
    )


def build_claim(
    claim_id: str,
    source_item_id: str,
    quarter: str,
    topic: str,
    polarity: ClaimPolarity,
    confidence_language: ConfidenceLanguage,
    statement: str,
    importance_score: float,
    specificity_score: float,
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
        importance_score=importance_score,
        specificity_score=specificity_score,
        evidence=[
            EvidenceRef(
                evidence_id=f"evidence_{claim_id}",
                source_item_id=source_item_id,
                quote=statement,
                speaker="Chief Executive Officer",
            )
        ],
        extracted_at=datetime(2026, 4, 11, 18, 5, tzinfo=UTC),
    )


def test_narrative_drift_service_computes_current_quarter_topic_states() -> None:
    company = build_company()
    source_items = [
        build_source_item("source_q1_mgmt", "FY2026-Q1", NarrativeSide.MANAGEMENT),
        build_source_item("source_q2_mgmt", "FY2026-Q2", NarrativeSide.MANAGEMENT),
    ]
    claims = [
        build_claim(
            "claim_q1_ai",
            "source_q1_mgmt",
            "FY2026-Q1",
            "AI demand",
            ClaimPolarity.NEGATIVE,
            ConfidenceLanguage.QUALIFIED,
            "AI demand softened late in the quarter.",
            0.78,
            0.44,
        ),
        build_claim(
            "claim_q1_supply",
            "source_q1_mgmt",
            "FY2026-Q1",
            "Supply constraints",
            ClaimPolarity.NEGATIVE,
            ConfidenceLanguage.QUALIFIED,
            "Packaging constraints remained elevated through the quarter.",
            0.82,
            0.61,
        ),
        build_claim(
            "claim_q2_ai",
            "source_q2_mgmt",
            "FY2026-Q2",
            "AI demand",
            ClaimPolarity.POSITIVE,
            ConfidenceLanguage.ASSERTIVE,
            "AI demand reaccelerated across hyperscalers.",
            0.9,
            0.79,
        ),
    ]
    service = NarrativeDriftService(
        company_repository=InMemoryCompanyRepository([company]),
        source_item_repository=InMemorySourceItemRepository(source_items),
        claim_repository=InMemoryClaimRepository(claims),
    )

    topic_states = service.list_topic_states("company_nvda")
    topic_states_by_topic = {topic_state.topic: topic_state for topic_state in topic_states}

    ai_demand_state = topic_states_by_topic["AI demand"]
    assert ai_demand_state.quarter == "FY2026-Q2"
    assert ai_demand_state.mention_count == 1
    assert ai_demand_state.sentiment_score == 0.75
    assert ai_demand_state.management_confidence_score == 0.85
    assert ai_demand_state.specificity_score == 0.79
    assert ai_demand_state.omission_signal is False
    assert ai_demand_state.drift_score == 0.45
    assert ai_demand_state.drift_band == "emerging"

    supply_state = topic_states_by_topic["Supply constraints"]
    assert supply_state.mention_count == 0
    assert supply_state.omission_signal is True
    assert supply_state.drift_score == 0.68
    assert supply_state.drift_band == "shifting"
