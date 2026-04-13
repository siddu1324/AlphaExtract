from app.domain.models import Claim
from app.schemas.base import ApiSchema


class ClaimExtractionRequest(ApiSchema):
    company_id: str
    source_item_id: str


class ClaimExtractionResponse(ApiSchema):
    company_id: str
    source_item_id: str
    claims: list[Claim]
