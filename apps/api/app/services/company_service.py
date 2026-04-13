from app.domain.models import Company
from app.repositories.in_memory import InMemoryCompanyRepository
from app.schemas.company import CompanyCreateRequest, CompanyUpdateRequest
from app.services.errors import ResourceConflictError, ResourceNotFoundError


class CompanyService:
    def __init__(self, repository: InMemoryCompanyRepository):
        self._repository = repository

    def list_companies(self) -> list[Company]:
        return self._repository.list()

    def get_company(self, company_id: str) -> Company:
        company = self._repository.get(company_id)
        if company is None:
            msg = f"Company '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return company

    def create_company(self, request: CompanyCreateRequest) -> Company:
        company_id = request.company_id or f"company_{request.ticker.lower()}"

        if self._repository.get(company_id) is not None:
            msg = f"Company '{company_id}' already exists."
            raise ResourceConflictError(msg)

        company = Company(
            company_id=company_id,
            ticker=request.ticker,
            name=request.name,
            sector=request.sector,
            primary_exchange=request.primary_exchange,
            fiscal_calendar=request.fiscal_calendar,
            watchlist_enabled=request.watchlist_enabled,
        )

        return self._repository.put(company)

    def update_company(self, company_id: str, request: CompanyUpdateRequest) -> Company:
        current = self.get_company(company_id)
        updated_payload = current.model_dump() | request.model_dump(exclude_unset=True)
        updated_company = Company.model_validate(updated_payload)
        return self._repository.put(updated_company)

    def delete_company(self, company_id: str) -> None:
        self.get_company(company_id)
        self._repository.delete(company_id)
