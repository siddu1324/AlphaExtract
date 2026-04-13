from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.errors import not_found_error
from app.dependencies import get_narrative_drift_service
from app.schemas.contracts import TopicStatesResponse
from app.services.errors import ResourceNotFoundError
from app.services.narrative_drift_service import NarrativeDriftService

router = APIRouter(prefix="/drift", tags=["drift"])


@router.get("/{company_id}", response_model=TopicStatesResponse)
def list_topic_states(
    company_id: str,
    narrative_drift_service: Annotated[
        NarrativeDriftService,
        Depends(get_narrative_drift_service),
    ],
) -> TopicStatesResponse:
    try:
        return TopicStatesResponse(
            company_id=company_id,
            topic_states=narrative_drift_service.list_topic_states(company_id),
        )
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
