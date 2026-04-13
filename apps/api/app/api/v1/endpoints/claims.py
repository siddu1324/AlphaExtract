from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.errors import not_found_error, provider_unavailable_error
from app.dependencies import get_claim_service
from app.schemas.claims import ClaimExtractionRequest, ClaimExtractionResponse
from app.schemas.contracts import ClaimsResponse
from app.services.claim_service import ClaimService
from app.services.errors import ProviderConfigurationError, ResourceNotFoundError

router = APIRouter(prefix="/claims", tags=["claims"])


@router.get("/{company_id}", response_model=ClaimsResponse)
def list_claims(
    company_id: str,
    claim_service: Annotated[ClaimService, Depends(get_claim_service)],
) -> ClaimsResponse:
    try:
        return ClaimsResponse(company_id=company_id, claims=claim_service.list_claims(company_id))
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
    except ProviderConfigurationError as error:
        raise provider_unavailable_error(str(error)) from error


@router.post("/extract", response_model=ClaimExtractionResponse)
def extract_claims(
    request: ClaimExtractionRequest,
    claim_service: Annotated[ClaimService, Depends(get_claim_service)],
) -> ClaimExtractionResponse:
    try:
        claims = claim_service.extract_claims(request)
        return ClaimExtractionResponse(
            company_id=request.company_id,
            source_item_id=request.source_item_id,
            claims=claims,
        )
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
    except ProviderConfigurationError as error:
        raise provider_unavailable_error(str(error)) from error
