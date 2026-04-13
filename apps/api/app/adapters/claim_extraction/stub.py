from app.domain.models import Claim, Company, SourceItem


class GeminiClaimExtractionProviderStub:
    provider_name = "gemini-claim-extraction-stub"

    def extract(
        self,
        company: Company,
        source_item: SourceItem,
    ) -> list[Claim]:
        msg = "Gemini claim extraction is not implemented yet."
        raise NotImplementedError(msg)
