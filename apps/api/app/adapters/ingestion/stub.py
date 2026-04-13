from app.domain.models import Company, SourceItem
from app.schemas.ingestion import (
    FilingIngestionRequest,
    SocialIngestionRequest,
    TranscriptIngestionRequest,
)


class VertexTranscriptIngestionAdapterStub:
    adapter_name = "vertex-transcript-stub"

    def normalize(
        self,
        company: Company,
        request: TranscriptIngestionRequest,
    ) -> SourceItem:
        msg = "Vertex transcript ingestion is not implemented yet."
        raise NotImplementedError(msg)


class SecFilingIngestionAdapterStub:
    adapter_name = "sec-filing-stub"

    def normalize(
        self,
        company: Company,
        request: FilingIngestionRequest,
    ) -> SourceItem:
        msg = "SEC filing ingestion is not implemented yet."
        raise NotImplementedError(msg)


class NewsSocialIngestionAdapterStub:
    adapter_name = "news-social-stub"

    def normalize(
        self,
        company: Company,
        request: SocialIngestionRequest,
    ) -> SourceItem:
        msg = "News/social ingestion is not implemented yet."
        raise NotImplementedError(msg)
