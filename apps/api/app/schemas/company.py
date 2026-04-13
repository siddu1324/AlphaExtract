from app.domain.models import Company
from app.schemas.base import ApiSchema


class CompanyCreateRequest(ApiSchema):
    company_id: str | None = None
    ticker: str
    name: str
    sector: str | None = None
    primary_exchange: str | None = None
    fiscal_calendar: str | None = None
    watchlist_enabled: bool = True


class CompanyUpdateRequest(ApiSchema):
    ticker: str | None = None
    name: str | None = None
    sector: str | None = None
    primary_exchange: str | None = None
    fiscal_calendar: str | None = None
    watchlist_enabled: bool | None = None


class CompaniesResponse(ApiSchema):
    companies: list[Company]
