from dataclasses import dataclass

from app.services.auth_service import AuthService
from app.services.claim_service import ClaimService
from app.services.company_service import CompanyService
from app.services.contradiction_service import ContradictionService
from app.services.graph_service import GraphService
from app.services.ingestion_service import IngestionService
from app.services.live_console_service import LiveConsoleService
from app.services.narrative_drift_service import NarrativeDriftService
from app.services.report_service import ReportService
from app.services.watchlist_service import WatchlistService


@dataclass(slots=True)
class ServiceContainer:
    auth_service: AuthService
    claim_service: ClaimService
    company_service: CompanyService
    contradiction_service: ContradictionService
    graph_service: GraphService
    watchlist_service: WatchlistService
    ingestion_service: IngestionService
    narrative_drift_service: NarrativeDriftService
    report_service: ReportService
    live_console_service: LiveConsoleService
