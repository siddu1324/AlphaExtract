from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.errors import not_found_error
from app.dependencies import get_ingestion_service
from app.schemas.contracts import SourceItemsResponse
from app.schemas.ingestion import (
    FilingIngestionRequest,
    IngestionJobResponse,
    IngestionJobsResponse,
    SocialIngestionRequest,
    TranscriptIngestionRequest,
)
from app.services.errors import ResourceNotFoundError
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/ingestion", tags=["ingestion"])


@router.get("/jobs", response_model=IngestionJobsResponse)
def list_ingestion_jobs(
    ingestion_service: Annotated[IngestionService, Depends(get_ingestion_service)],
) -> IngestionJobsResponse:
    return IngestionJobsResponse(jobs=ingestion_service.list_jobs())


@router.get("/source-items/{company_id}", response_model=SourceItemsResponse)
def list_source_items(
    company_id: str,
    ingestion_service: Annotated[IngestionService, Depends(get_ingestion_service)],
) -> SourceItemsResponse:
    try:
        return SourceItemsResponse(
            company_id=company_id,
            source_items=ingestion_service.list_source_items(company_id),
        )
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error


@router.post(
    "/transcript",
    response_model=IngestionJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def queue_transcript_ingestion(
    request: TranscriptIngestionRequest,
    ingestion_service: Annotated[IngestionService, Depends(get_ingestion_service)],
) -> IngestionJobResponse:
    try:
        return IngestionJobResponse(job=ingestion_service.queue_transcript(request))
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error


@router.post(
    "/filing",
    response_model=IngestionJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def queue_filing_ingestion(
    request: FilingIngestionRequest,
    ingestion_service: Annotated[IngestionService, Depends(get_ingestion_service)],
) -> IngestionJobResponse:
    try:
        return IngestionJobResponse(job=ingestion_service.queue_filing(request))
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error


@router.post(
    "/social",
    response_model=IngestionJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def queue_social_ingestion(
    request: SocialIngestionRequest,
    ingestion_service: Annotated[IngestionService, Depends(get_ingestion_service)],
) -> IngestionJobResponse:
    try:
        return IngestionJobResponse(job=ingestion_service.queue_social(request))
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
