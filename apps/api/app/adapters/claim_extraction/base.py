from __future__ import annotations

from typing import Protocol

from app.domain.models import Claim, Company, SourceItem


class ClaimExtractionProvider(Protocol):
    provider_name: str

    def extract(
        self,
        company: Company,
        source_item: SourceItem,
    ) -> list[Claim]: ...
