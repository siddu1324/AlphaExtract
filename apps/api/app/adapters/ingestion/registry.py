from app.adapters.ingestion.base import IngestionAdapterRegistry
from app.adapters.ingestion.mock import (
    MockFilingIngestionAdapter,
    MockSocialIngestionAdapter,
    MockTranscriptIngestionAdapter,
)
from app.adapters.ingestion.stub import (
    NewsSocialIngestionAdapterStub,
    SecFilingIngestionAdapterStub,
    VertexTranscriptIngestionAdapterStub,
)


def build_ingestion_adapter_registry(mode: str = "mock") -> IngestionAdapterRegistry:
    if mode == "mock":
        return IngestionAdapterRegistry(
            transcript=MockTranscriptIngestionAdapter(),
            filing=MockFilingIngestionAdapter(),
            social=MockSocialIngestionAdapter(),
        )

    if mode == "stub-real":
        return IngestionAdapterRegistry(
            transcript=VertexTranscriptIngestionAdapterStub(),
            filing=SecFilingIngestionAdapterStub(),
            social=NewsSocialIngestionAdapterStub(),
        )

    msg = f"Unsupported ingestion adapter mode '{mode}'."
    raise ValueError(msg)
