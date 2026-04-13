from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.domain.models import Company, SourceItem
from app.schemas.ingestion import (
    FilingIngestionRequest,
    SocialIngestionRequest,
    TranscriptIngestionRequest,
)


class TranscriptIngestionAdapter(Protocol):
    adapter_name: str

    def normalize(
        self,
        company: Company,
        request: TranscriptIngestionRequest,
    ) -> SourceItem: ...


class FilingIngestionAdapter(Protocol):
    adapter_name: str

    def normalize(
        self,
        company: Company,
        request: FilingIngestionRequest,
    ) -> SourceItem: ...


class SocialIngestionAdapter(Protocol):
    adapter_name: str

    def normalize(
        self,
        company: Company,
        request: SocialIngestionRequest,
    ) -> SourceItem: ...


@dataclass(slots=True)
class IngestionAdapterRegistry:
    transcript: TranscriptIngestionAdapter
    filing: FilingIngestionAdapter
    social: SocialIngestionAdapter
