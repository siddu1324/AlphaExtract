import json
from pathlib import Path

from app.schemas.contracts import (
    CompaniesResponse,
    CompanyNarrativeSnapshotResponse,
)

ROOT_DIR = Path(__file__).resolve().parents[3]
FIXTURE_PATH = ROOT_DIR / "tests" / "fixtures" / "domain_entities.json"


def load_fixture() -> dict:
    return json.loads(FIXTURE_PATH.read_text())


def test_company_narrative_snapshot_contract_parses_fixture() -> None:
    fixture = load_fixture()
    snapshot_payload = {
        key: fixture[key]
        for key in [
            "company",
            "source_items",
            "claims",
            "topic_states",
            "contradictions",
            "tone_events",
            "qa_hotspots",
            "report",
        ]
    }
    payload = CompanyNarrativeSnapshotResponse.model_validate(snapshot_payload)

    assert payload.company.ticker == "NVDA"
    assert payload.source_items[0].source_key == "earnings_transcript:NVDA-FY2026Q1-CALL"
    assert payload.claims[0].evidence_count == 1
    assert payload.report.report_type == "post_earnings"


def test_companies_response_serializes_multiple_companies() -> None:
    fixture = load_fixture()["company"]
    payload = CompaniesResponse.model_validate({"companies": [fixture, fixture]})

    assert len(payload.companies) == 2
    assert payload.model_dump()["companies"][0]["ticker"] == "NVDA"
