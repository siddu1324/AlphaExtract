from __future__ import annotations

import re
from datetime import UTC, datetime

from app.domain.models import Company, NarrativeSide, SourceItem, SourceType
from app.schemas.ingestion import (
    FilingIngestionRequest,
    SocialIngestionRequest,
    TranscriptIngestionRequest,
)


def _slugify(value: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return normalized or "item"


def _resolve_published_at(published_at: datetime | None) -> datetime:
    return published_at or datetime.now(tz=UTC)


class MockTranscriptIngestionAdapter:
    adapter_name = "mock-transcript"

    def normalize(
        self,
        company: Company,
        request: TranscriptIngestionRequest,
    ) -> SourceItem:
        slug = _slugify(f"{company.ticker}-{request.quarter}-{request.title}")

        return SourceItem(
            source_item_id=f"source_{slug}",
            company_id=company.company_id,
            source_type=SourceType.EARNINGS_TRANSCRIPT,
            title=request.title,
            published_at=_resolve_published_at(request.published_at),
            quarter=request.quarter,
            source_label=request.source_label or "Transcript upload",
            external_id=f"{company.ticker}-{request.quarter}-{_slugify(request.title)}",
            narrative_side=NarrativeSide.MANAGEMENT,
            content=request.content,
            metadata={
                "adapter": self.adapter_name,
                "content_length": len(request.content),
            },
        )


class MockFilingIngestionAdapter:
    adapter_name = "mock-filing"

    def normalize(
        self,
        company: Company,
        request: FilingIngestionRequest,
    ) -> SourceItem:
        slug = _slugify(f"{company.ticker}-{request.quarter}-{request.filing_type}-{request.title}")

        return SourceItem(
            source_item_id=f"source_{slug}",
            company_id=company.company_id,
            source_type=SourceType.SEC_FILING,
            title=request.title,
            published_at=_resolve_published_at(request.published_at),
            quarter=request.quarter,
            source_label=request.source_label or f"Official filing ({request.filing_type})",
            external_id=f"{company.ticker}-{request.quarter}-{request.filing_type}-{_slugify(request.title)}",
            narrative_side=NarrativeSide.REGULATORY,
            content=request.content,
            metadata={
                "adapter": self.adapter_name,
                "filing_type": request.filing_type,
                "content_length": len(request.content),
            },
        )


class MockSocialIngestionAdapter:
    adapter_name = "mock-social"

    def normalize(
        self,
        company: Company,
        request: SocialIngestionRequest,
    ) -> SourceItem:
        quarter = request.quarter or "UNSPECIFIED"
        slug = _slugify(f"{company.ticker}-{request.source_label}-{request.title}")

        return SourceItem(
            source_item_id=f"source_{slug}",
            company_id=company.company_id,
            source_type=SourceType.SOCIAL_MEDIA,
            title=request.title,
            published_at=_resolve_published_at(request.published_at),
            quarter=quarter,
            source_label=request.source_label,
            external_id=f"{company.ticker}-SOCIAL-{_slugify(request.title)}",
            narrative_side=NarrativeSide.MARKET,
            content=request.content,
            metadata={
                "adapter": self.adapter_name,
                "content_length": len(request.content),
            },
        )
