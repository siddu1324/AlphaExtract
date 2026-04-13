from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.errors import not_found_error, provider_unavailable_error
from app.dependencies import get_graph_service
from app.schemas.graph import ClaimGraphResponse
from app.services.errors import ProviderConfigurationError, ResourceNotFoundError
from app.services.graph_service import GraphService

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("/{company_id}", response_model=ClaimGraphResponse)
def get_company_graph(
    company_id: str,
    graph_service: Annotated[GraphService, Depends(get_graph_service)],
) -> ClaimGraphResponse:
    try:
        return ClaimGraphResponse(graph=graph_service.get_company_graph(company_id))
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
    except ProviderConfigurationError as error:
        raise provider_unavailable_error(str(error)) from error


@router.post("/{company_id}/sync", response_model=ClaimGraphResponse)
def sync_company_graph(
    company_id: str,
    graph_service: Annotated[GraphService, Depends(get_graph_service)],
) -> ClaimGraphResponse:
    try:
        return ClaimGraphResponse(graph=graph_service.sync_company_graph(company_id))
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
    except ProviderConfigurationError as error:
        raise provider_unavailable_error(str(error)) from error
