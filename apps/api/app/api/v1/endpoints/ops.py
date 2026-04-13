from fastapi import APIRouter, Request

from app.core.config import Settings, get_settings
from app.schemas.ops import (
    AdapterModes,
    ProviderReadiness,
    RequestCorrelation,
    RuntimeDiagnosticsResponse,
    RuntimeProviderReadiness,
)

router = APIRouter(prefix="/ops", tags=["ops"])


@router.get("/runtime", response_model=RuntimeDiagnosticsResponse)
def read_runtime_diagnostics(request: Request) -> RuntimeDiagnosticsResponse:
    settings = get_runtime_settings(request)

    return RuntimeDiagnosticsResponse(
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        adapter_modes=AdapterModes(
            ingestion=settings.ingestion_adapter_mode,
            claim_extraction=settings.claim_extraction_provider_mode,
            graph_store=settings.graph_store_mode,
        ),
        provider_readiness=RuntimeProviderReadiness(
            gemini=ProviderReadiness(
                enabled=settings.claim_extraction_provider_mode == "gemini",
                configured=bool(settings.gemini_project_id),
                required_env_vars=["GEMINI_PROJECT_ID"],
            ),
            neo4j=ProviderReadiness(
                enabled=settings.graph_store_mode == "neo4j",
                configured=all(
                    [
                        settings.neo4j_uri,
                        settings.neo4j_username,
                        settings.neo4j_password,
                    ]
                ),
                required_env_vars=[
                    "NEO4J_URI",
                    "NEO4J_USERNAME",
                    "NEO4J_PASSWORD",
                ],
            ),
        ),
        request_correlation=RequestCorrelation(
            header_name="X-Request-ID",
            log_event="request.completed",
        ),
        allowed_web_origins=settings.cors_origins,
    )


def get_runtime_settings(request: Request) -> Settings:
    settings = getattr(request.app.state, "settings", None)
    if isinstance(settings, Settings):
        return settings
    return get_settings()
