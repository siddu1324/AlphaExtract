from app.adapters.ingestion.mock import (
    MockFilingIngestionAdapter,
    MockSocialIngestionAdapter,
    MockTranscriptIngestionAdapter,
)
from app.adapters.ingestion.registry import build_ingestion_adapter_registry
from app.domain.models import Company, NarrativeSide, SourceType
from app.repositories.in_memory import (
    InMemoryCompanyRepository,
    InMemoryIngestionJobRepository,
    InMemorySourceItemRepository,
)
from app.schemas.ingestion import (
    FilingIngestionRequest,
    SocialIngestionRequest,
    TranscriptIngestionRequest,
)
from app.services.ingestion_service import IngestionService


def build_company() -> Company:
    return Company(
        company_id="company_nvda",
        ticker="NVDA",
        name="NVIDIA Corporation",
        sector="Semiconductors",
        primary_exchange="NASDAQ",
        fiscal_calendar="JAN",
    )


def test_mock_transcript_adapter_normalizes_transcript_payload() -> None:
    adapter = MockTranscriptIngestionAdapter()
    source_item = adapter.normalize(
        build_company(),
        TranscriptIngestionRequest(
            company_id="company_nvda",
            title="NVIDIA FY2026 Q2 Earnings Call Transcript",
            quarter="FY2026-Q2",
            content="Management highlighted hyperscaler demand and packaging constraints.",
        ),
    )

    assert source_item.source_type == SourceType.EARNINGS_TRANSCRIPT
    assert source_item.narrative_side == NarrativeSide.MANAGEMENT
    assert source_item.quarter == "FY2026-Q2"
    assert source_item.metadata["adapter"] == "mock-transcript"


def test_mock_filing_adapter_normalizes_filing_payload() -> None:
    adapter = MockFilingIngestionAdapter()
    source_item = adapter.normalize(
        build_company(),
        FilingIngestionRequest(
            company_id="company_nvda",
            title="NVIDIA FY2026 Q2 10-Q",
            quarter="FY2026-Q2",
            filing_type="10-Q",
            content="The filing discussed packaging bottlenecks and margin mix pressure.",
        ),
    )

    assert source_item.source_type == SourceType.SEC_FILING
    assert source_item.narrative_side == NarrativeSide.REGULATORY
    assert source_item.metadata["filing_type"] == "10-Q"


def test_mock_social_adapter_normalizes_social_payload() -> None:
    adapter = MockSocialIngestionAdapter()
    source_item = adapter.normalize(
        build_company(),
        SocialIngestionRequest(
            company_id="company_nvda",
            title="FinTwit thread on packaging lead times",
            source_label="X / FinTwit",
            content="Investors continue debating packaging capacity and gross margin timing.",
        ),
    )

    assert source_item.source_type == SourceType.SOCIAL_MEDIA
    assert source_item.narrative_side == NarrativeSide.MARKET
    assert source_item.quarter == "UNSPECIFIED"
    assert source_item.metadata["adapter"] == "mock-social"


def test_build_ingestion_adapter_registry_defaults_to_mock_mode() -> None:
    registry = build_ingestion_adapter_registry()

    assert registry.transcript.adapter_name == "mock-transcript"
    assert registry.filing.adapter_name == "mock-filing"
    assert registry.social.adapter_name == "mock-social"


def test_ingestion_service_persists_normalized_source_items() -> None:
    company = build_company()
    service = IngestionService(
        company_repository=InMemoryCompanyRepository([company]),
        job_repository=InMemoryIngestionJobRepository(),
        source_item_repository=InMemorySourceItemRepository([]),
        adapter_registry=build_ingestion_adapter_registry(),
    )

    job = service.queue_transcript(
        TranscriptIngestionRequest(
            company_id="company_nvda",
            title="NVIDIA FY2026 Q2 Earnings Call Transcript",
            quarter="FY2026-Q2",
            content="Management highlighted hyperscaler demand and packaging constraints.",
        )
    )
    source_items = service.list_source_items("company_nvda")

    assert job.source_item_id == source_items[-1].source_item_id
    assert job.adapter_name == "mock-transcript"
    assert source_items[-1].source_key.startswith("earnings_transcript:")
