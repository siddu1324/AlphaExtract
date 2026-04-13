from app.adapters.claim_extraction.base import ClaimExtractionProvider
from app.domain.models import Claim, Company, SourceItem
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
from app.schemas.claims import ClaimExtractionRequest
from app.services.errors import ResourceNotFoundError


class ClaimService:
    def __init__(
        self,
        company_repository: InMemoryCompanyRepository,
        source_item_repository: InMemorySourceItemRepository,
        claim_repository: InMemoryClaimRepository,
        extraction_provider: ClaimExtractionProvider,
    ):
        self._company_repository = company_repository
        self._source_item_repository = source_item_repository
        self._claim_repository = claim_repository
        self._extraction_provider = extraction_provider

    def list_claims(self, company_id: str) -> list[Claim]:
        self._require_company(company_id)
        return self._claim_repository.list_by_company(company_id)

    def extract_claims(self, request: ClaimExtractionRequest) -> list[Claim]:
        company = self._require_company(request.company_id)
        source_item = self._require_source_item(request.source_item_id)

        if source_item.company_id != company.company_id:
            msg = (
                f"Source item '{request.source_item_id}' does not belong to "
                f"company '{request.company_id}'."
            )
            raise ResourceNotFoundError(msg)

        claims = self._extraction_provider.extract(company, source_item)
        return self._claim_repository.put_many(claims)

    def _require_company(self, company_id: str) -> Company:
        company = self._company_repository.get(company_id)
        if company is None:
            msg = f"Company '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return company

    def _require_source_item(self, source_item_id: str) -> SourceItem:
        source_item = self._source_item_repository.get(source_item_id)
        if source_item is None:
            msg = f"Source item '{source_item_id}' was not found."
            raise ResourceNotFoundError(msg)
        return source_item
