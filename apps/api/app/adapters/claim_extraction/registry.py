from __future__ import annotations

from typing import TYPE_CHECKING

from app.adapters.claim_extraction.base import ClaimExtractionProvider
from app.adapters.claim_extraction.gemini import (
    GeminiClaimExtractionClient,
    GeminiClaimExtractionProvider,
    GeminiProviderConfig,
    build_default_gemini_client,
)
from app.adapters.claim_extraction.mock import MockClaimExtractionProvider

if TYPE_CHECKING:
    from app.core.config import Settings


def _normalize_mode(mode: str) -> str:
    normalized = mode.strip().lower()
    if normalized in {"stub-real", "gemini-stub"}:
        return "gemini"
    return normalized


def build_claim_extraction_provider(
    mode: str = "mock",
    settings: Settings | None = None,
    client: GeminiClaimExtractionClient | None = None,
) -> ClaimExtractionProvider:
    normalized_mode = _normalize_mode(mode)

    if normalized_mode == "mock":
        return MockClaimExtractionProvider()

    if normalized_mode == "gemini":
        gemini_config = GeminiProviderConfig(
            project_id=settings.gemini_project_id if settings is not None else None,
            location=settings.gemini_location if settings is not None else "us-central1",
            model=settings.gemini_model if settings is not None else "gemini-2.5-pro",
        )
        gemini_client = client or build_default_gemini_client(gemini_config)
        return GeminiClaimExtractionProvider(client=gemini_client, config=gemini_config)

    msg = f"Unsupported claim extraction provider mode '{mode}'."
    raise ValueError(msg)
