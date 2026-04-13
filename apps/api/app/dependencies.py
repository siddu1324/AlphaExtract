from typing import Annotated

from fastapi import Depends, Request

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


def get_container(request: Request) -> ServiceContainer:
    return request.app.state.container


ContainerDependency = Annotated[ServiceContainer, Depends(get_container)]


def get_auth_service(container: ContainerDependency) -> AuthService:
    return container.auth_service


def get_claim_service(container: ContainerDependency) -> ClaimService:
    return container.claim_service


def get_company_service(container: ContainerDependency) -> CompanyService:
    return container.company_service


def get_contradiction_service(container: ContainerDependency) -> ContradictionService:
    return container.contradiction_service


def get_graph_service(container: ContainerDependency) -> GraphService:
    return container.graph_service


def get_watchlist_service(container: ContainerDependency) -> WatchlistService:
    return container.watchlist_service


def get_ingestion_service(container: ContainerDependency) -> IngestionService:
    return container.ingestion_service


def get_narrative_drift_service(
    container: ContainerDependency,
) -> NarrativeDriftService:
    return container.narrative_drift_service


def get_report_service(container: ContainerDependency) -> ReportService:
    return container.report_service


def get_live_console_service(container: ContainerDependency) -> LiveConsoleService:
    return container.live_console_service
