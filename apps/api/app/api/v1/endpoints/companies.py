from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.api.errors import conflict_error, not_found_error
from app.dependencies import get_company_service
from app.domain.models import Company
from app.schemas.company import CompaniesResponse, CompanyCreateRequest, CompanyUpdateRequest
from app.services.company_service import CompanyService
from app.services.errors import ResourceConflictError, ResourceNotFoundError

router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("", response_model=CompaniesResponse)
def list_companies(
    company_service: Annotated[CompanyService, Depends(get_company_service)],
) -> CompaniesResponse:
    return CompaniesResponse(companies=company_service.list_companies())


@router.post("", response_model=Company, status_code=status.HTTP_201_CREATED)
def create_company(
    request: CompanyCreateRequest,
    company_service: Annotated[CompanyService, Depends(get_company_service)],
) -> Company:
    try:
        return company_service.create_company(request)
    except ResourceConflictError as error:
        raise conflict_error(str(error)) from error


@router.get("/{company_id}", response_model=Company)
def get_company(
    company_id: str,
    company_service: Annotated[CompanyService, Depends(get_company_service)],
) -> Company:
    try:
        return company_service.get_company(company_id)
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error


@router.patch("/{company_id}", response_model=Company)
def update_company(
    company_id: str,
    request: CompanyUpdateRequest,
    company_service: Annotated[CompanyService, Depends(get_company_service)],
) -> Company:
    try:
        return company_service.update_company(company_id, request)
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_company(
    company_id: str,
    company_service: Annotated[CompanyService, Depends(get_company_service)],
) -> Response:
    try:
        company_service.delete_company(company_id)
    except ResourceNotFoundError as error:
        raise not_found_error(str(error)) from error

    return Response(status_code=status.HTTP_204_NO_CONTENT)
