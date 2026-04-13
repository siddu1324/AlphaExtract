from app.schemas.base import ApiSchema


class AdapterModes(ApiSchema):
    ingestion: str
    claim_extraction: str
    graph_store: str


class ProviderReadiness(ApiSchema):
    enabled: bool
    configured: bool
    required_env_vars: list[str]


class RuntimeProviderReadiness(ApiSchema):
    gemini: ProviderReadiness
    neo4j: ProviderReadiness


class RequestCorrelation(ApiSchema):
    header_name: str
    log_event: str


class RuntimeDiagnosticsResponse(ApiSchema):
    service: str
    version: str
    environment: str
    adapter_modes: AdapterModes
    provider_readiness: RuntimeProviderReadiness
    request_correlation: RequestCorrelation
    allowed_web_origins: list[str]
