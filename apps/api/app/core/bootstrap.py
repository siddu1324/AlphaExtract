import json
from pathlib import Path

from app.adapters.claim_extraction.registry import build_claim_extraction_provider
from app.adapters.graph.registry import build_claim_graph_store
from app.adapters.ingestion.registry import build_ingestion_adapter_registry
from app.core.config import get_settings
from app.domain.models import (
    Claim,
    Company,
    Contradiction,
    QAHotspot,
    Report,
    SourceItem,
    ToneEvent,
)
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemoryContradictionRepository,
    InMemoryIngestionJobRepository,
    InMemoryQAHotspotRepository,
    InMemoryReportRepository,
    InMemorySourceItemRepository,
    InMemoryToneEventRepository,
    InMemoryWatchlistRepository,
)
from app.schemas.watchlist import WatchlistCreateRequest
from app.services.auth_service import AuthService
from app.services.claim_service import ClaimService
from app.services.company_service import CompanyService
from app.services.container import ServiceContainer
from app.services.contradiction_service import ContradictionService
from app.services.graph_service import GraphService
from app.services.ingestion_service import IngestionService
from app.services.live_console_service import LiveConsoleService
from app.services.narrative_drift_service import NarrativeDriftService
from app.services.report_service import ReportService
from app.services.watchlist_service import WatchlistService

ROOT_DIR = Path(__file__).resolve().parents[4]
FIXTURE_PATH = ROOT_DIR / "tests" / "fixtures" / "domain_entities.json"


def load_seed_payload() -> dict:
    return json.loads(FIXTURE_PATH.read_text())


def create_service_container() -> ServiceContainer:
    payload = load_seed_payload()
    settings = get_settings()

    company_repository = InMemoryCompanyRepository([Company.model_validate(payload["company"])])
    source_item_repository = InMemorySourceItemRepository(
        [SourceItem.model_validate(item) for item in payload.get("source_items", [])]
    )
    claim_repository = InMemoryClaimRepository(
        [Claim.model_validate(item) for item in payload.get("claims", [])]
    )
    contradiction_repository = InMemoryContradictionRepository(
        [Contradiction.model_validate(item) for item in payload.get("contradictions", [])]
    )
    tone_event_repository = InMemoryToneEventRepository(
        [ToneEvent.model_validate(item) for item in payload.get("tone_events", [])]
    )
    qa_hotspot_repository = InMemoryQAHotspotRepository(
        [QAHotspot.model_validate(item) for item in payload.get("qa_hotspots", [])]
    )
    watchlist_service = WatchlistService(
        company_repository=company_repository,
        watchlist_repository=InMemoryWatchlistRepository([]),
    )

    for entry in payload.get("watchlist", []):
        watchlist_service.create_entry(WatchlistCreateRequest.model_validate(entry))

    report_repository = InMemoryReportRepository(
        [
            Report.model_validate(payload["report"]),
            Report.model_validate(payload["pre_earnings_report"]),
        ]
    )
    job_repository = InMemoryIngestionJobRepository()
    claim_extraction_provider = build_claim_extraction_provider(
        mode=settings.claim_extraction_provider_mode,
        settings=settings,
    )
    graph_store = build_claim_graph_store(
        mode=settings.graph_store_mode,
        settings=settings,
    )
    adapter_registry = build_ingestion_adapter_registry(settings.ingestion_adapter_mode)

    contradiction_service = ContradictionService(
        company_repository=company_repository,
        source_item_repository=source_item_repository,
        claim_repository=claim_repository,
    )

    return ServiceContainer(
        auth_service=AuthService(),
        claim_service=ClaimService(
            company_repository=company_repository,
            source_item_repository=source_item_repository,
            claim_repository=claim_repository,
            extraction_provider=claim_extraction_provider,
        ),
        company_service=CompanyService(company_repository),
        contradiction_service=contradiction_service,
        graph_service=GraphService(
            company_repository=company_repository,
            source_item_repository=source_item_repository,
            claim_repository=claim_repository,
            graph_store=graph_store,
        ),
        watchlist_service=watchlist_service,
        ingestion_service=IngestionService(
            company_repository=company_repository,
            job_repository=job_repository,
            source_item_repository=source_item_repository,
            adapter_registry=adapter_registry,
        ),
        narrative_drift_service=NarrativeDriftService(
            company_repository=company_repository,
            source_item_repository=source_item_repository,
            claim_repository=claim_repository,
        ),
        report_service=ReportService(report_repository),
        live_console_service=LiveConsoleService(
            company_repository=company_repository,
            source_item_repository=source_item_repository,
            claim_repository=claim_repository,
            contradiction_repository=contradiction_repository,
            tone_event_repository=tone_event_repository,
            qa_hotspot_repository=qa_hotspot_repository,
        ),
    )
