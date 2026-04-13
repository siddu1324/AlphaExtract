from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.errors import not_found_error
from app.dependencies import get_contradiction_service
from app.schemas.contracts import ContradictionsResponse
from app.services.contradiction_service import ContradictionService
from app.services.errors import ResourceNotFoundError

router = APIRouter(prefix="/contradictions", tags=["contradictions"])


@router.get("/{company_id}", response_model=ContradictionsResponse)
def list_contradictions(
    company_id: str,
    contradiction_service: Annotated[
        ContradictionService,
        Depends(get_contradiction_service),
    ],
) -> ContradictionsResponse:
    try:
        return ContradictionsResponse(
            company_id=company_id,
            contradictions=contradiction_service.list_contradictions(company_id),
        )
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
