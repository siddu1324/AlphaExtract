from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.errors import not_found_error
from app.dependencies import get_report_service
from app.schemas.contracts import ReportResponse
from app.services.errors import ResourceNotFoundError
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/pre-earnings/{company_id}", response_model=ReportResponse)
def get_pre_earnings_report(
    company_id: str,
    report_service: Annotated[ReportService, Depends(get_report_service)],
) -> ReportResponse:
    try:
        return ReportResponse(report=report_service.get_pre_earnings_report(company_id))
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error


@router.get("/post-earnings/{company_id}", response_model=ReportResponse)
def get_post_earnings_report(
    company_id: str,
    report_service: Annotated[ReportService, Depends(get_report_service)],
) -> ReportResponse:
    try:
        return ReportResponse(report=report_service.get_post_earnings_report(company_id))
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error
