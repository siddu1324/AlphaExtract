import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.domain.models import (
    Claim,
    Company,
    DriftBand,
    QAHotspot,
    Report,
    ToneEvent,
    TopicState,
)

ROOT_DIR = Path(__file__).resolve().parents[3]
FIXTURE_PATH = ROOT_DIR / "tests" / "fixtures" / "domain_entities.json"


def load_fixture() -> dict:
    return json.loads(FIXTURE_PATH.read_text())


def test_company_normalizes_ticker_to_uppercase() -> None:
    company = Company(
        company_id="company_nvda",
        ticker="nvda",
        name="NVIDIA Corporation",
        sector="Semiconductors",
        primary_exchange="NASDAQ",
        fiscal_calendar="JAN",
    )

    assert company.ticker == "NVDA"


def test_topic_state_computes_drift_band_from_score() -> None:
    topic_state = TopicState(
        company_id="company_nvda",
        quarter="FY2026-Q1",
        topic="AI demand",
        mention_count=18,
        sentiment_score=0.34,
        management_confidence_score=0.72,
        specificity_score=0.61,
        omission_signal=False,
        drift_score=0.68,
    )

    assert topic_state.drift_band == DriftBand.SHIFTING


def test_tone_event_rejects_end_before_start() -> None:
    with pytest.raises(ValidationError):
        ToneEvent(
            tone_event_id="tone_001",
            company_id="company_nvda",
            source_item_id="source_q1_call",
            signal_type="hesitation",
            speaker="Chief Executive Officer",
            start_ms=31_500,
            end_ms=29_000,
            confidence_score=0.63,
            note="Pacing instability around gross margin guidance.",
        )


def test_claim_requires_at_least_one_evidence_reference() -> None:
    with pytest.raises(ValidationError):
        Claim(
            claim_id="claim_001",
            company_id="company_nvda",
            source_item_id="source_q1_call",
            quarter="FY2026-Q1",
            topic="AI demand",
            statement="AI demand remains stronger than supply across hyperscalers.",
            polarity="positive",
            confidence_language="assertive",
            importance_score=0.91,
            specificity_score=0.74,
            evidence=[],
            extracted_at="2026-02-26T21:15:00Z",
        )


def test_report_exposes_section_ids_in_order() -> None:
    report = Report.model_validate(load_fixture()["report"])

    assert report.section_ids == [
        "executive-summary",
        "what-changed",
        "contradictions",
        "qa-hotspots",
        "evidence-appendix",
    ]


def test_fixture_entities_parse_into_domain_models() -> None:
    fixture = load_fixture()

    company = Company.model_validate(fixture["company"])
    claims = [Claim.model_validate(item) for item in fixture["claims"]]
    topic_states = [TopicState.model_validate(item) for item in fixture["topic_states"]]
    tone_events = [ToneEvent.model_validate(item) for item in fixture["tone_events"]]
    qa_hotspots = [QAHotspot.model_validate(item) for item in fixture["qa_hotspots"]]

    assert company.company_id == "company_nvda"
    assert len(claims) == 2
    assert topic_states[0].drift_band == DriftBand.SHIFTING
    assert tone_events[0].duration_ms == 4_400
    assert qa_hotspots[0].is_recurring is True
