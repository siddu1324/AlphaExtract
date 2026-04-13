from __future__ import annotations

import importlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Protocol

from pydantic import BaseModel, Field, ValidationError

from app.domain.models import (
    Claim,
    ClaimPolarity,
    Company,
    ConfidenceLanguage,
    EvidenceRef,
    SourceItem,
)
from app.services.errors import ProviderConfigurationError


@dataclass(slots=True, frozen=True)
class GeminiProviderConfig:
    project_id: str | None
    location: str
    model: str


@dataclass(slots=True, frozen=True)
class GeminiClaimDraft:
    topic: str
    statement: str
    polarity: ClaimPolarity
    confidence_language: ConfidenceLanguage
    importance_score: float
    specificity_score: float
    evidence_quote: str
    speaker: str | None = None


class GeminiClaimExtractionClient(Protocol):
    def extract_claim_drafts(
        self,
        company: Company,
        source_item: SourceItem,
        config: GeminiProviderConfig,
    ) -> list[GeminiClaimDraft]: ...


class VertexAIModel(Protocol):
    def generate_content(
        self,
        contents: str,
        generation_config: dict[str, object],
    ) -> object: ...


class GeminiClaimDraftPayload(BaseModel):
    topic: str
    statement: str
    polarity: ClaimPolarity
    confidence_language: ConfidenceLanguage
    importance_score: float = Field(ge=0.0, le=1.0)
    specificity_score: float = Field(ge=0.0, le=1.0)
    evidence_quote: str
    speaker: str | None = None


ImportModule = Callable[[str], Any]
VertexAIModelFactory = Callable[[GeminiProviderConfig], VertexAIModel]


def _build_claim_extraction_prompt(company: Company, source_item: SourceItem) -> str:
    return (
        "You are extracting financial narrative claims for AlphaExtract Live.\n"
        "Return valid JSON only using the shape "
        '{"claims":[{"topic":"...","statement":"...","polarity":"positive|negative|neutral|mixed",'
        '"confidence_language":"assertive|cautious|qualified|promotional",'
        '"importance_score":0.0,"specificity_score":0.0,"evidence_quote":"...","speaker":"..."}]}.\n'
        "Only emit claims directly supported by the source text.\n"
        f"Company: {company.name} ({company.ticker})\n"
        f"Quarter: {source_item.quarter}\n"
        f"Source type: {source_item.source_type.value}\n"
        f"Title: {source_item.title}\n"
        f"Source label: {source_item.source_label}\n"
        "Source content:\n"
        f"{source_item.content}"
    )


def _extract_response_text(response: object) -> str:
    text = getattr(response, "text", None)
    if isinstance(text, str) and text.strip():
        return text

    msg = "Gemini claim extraction did not return text content."
    raise ProviderConfigurationError(msg)


def _parse_response_payload(response_text: str) -> list[GeminiClaimDraft]:
    try:
        payload = json.loads(response_text)
    except json.JSONDecodeError as error:
        msg = "Gemini claim extraction must return valid JSON."
        raise ProviderConfigurationError(msg) from error

    raw_claims = payload.get("claims") if isinstance(payload, dict) else payload
    if not isinstance(raw_claims, list):
        msg = "Gemini claim extraction JSON must include a top-level 'claims' list."
        raise ProviderConfigurationError(msg)

    try:
        validated_claims = [
            GeminiClaimDraftPayload.model_validate(raw_claim) for raw_claim in raw_claims
        ]
    except ValidationError as error:
        msg = "Gemini claim extraction JSON did not match the expected schema."
        raise ProviderConfigurationError(msg) from error

    return [
        GeminiClaimDraft(
            topic=claim.topic,
            statement=claim.statement,
            polarity=claim.polarity,
            confidence_language=claim.confidence_language,
            importance_score=claim.importance_score,
            specificity_score=claim.specificity_score,
            evidence_quote=claim.evidence_quote,
            speaker=claim.speaker,
        )
        for claim in validated_claims
    ]


def _build_vertex_ai_model_factory(
    import_module: ImportModule = importlib.import_module,
) -> VertexAIModelFactory:
    vertexai_module = import_module("vertexai")
    generative_models_module = import_module("vertexai.generative_models")
    model_class = generative_models_module.GenerativeModel

    def factory(config: GeminiProviderConfig) -> VertexAIModel:
        vertexai_module.init(project=config.project_id, location=config.location)
        return model_class(config.model)

    return factory


def _resolve_speaker(source_item: SourceItem, speaker: str | None) -> str | None:
    if speaker:
        return speaker

    speakers = source_item.metadata.get("speakers")
    if isinstance(speakers, list) and speakers:
        primary_speaker = speakers[0]
        if isinstance(primary_speaker, str):
            return primary_speaker
    return None


class UnavailableGeminiClaimExtractionClient:
    def __init__(self, reason: str | None = None) -> None:
        self._reason = reason

    def extract_claim_drafts(
        self,
        company: Company,
        source_item: SourceItem,
        config: GeminiProviderConfig,
    ) -> list[GeminiClaimDraft]:
        del company, source_item

        if self._reason:
            raise ProviderConfigurationError(self._reason)

        if not config.project_id:
            msg = (
                "Gemini claim extraction requires GEMINI_PROJECT_ID when "
                "CLAIM_EXTRACTION_PROVIDER_MODE=gemini."
            )
            raise ProviderConfigurationError(msg)

        msg = (
            "Gemini claim extraction is configured but no runtime Gemini client is "
            "available yet. Use CLAIM_EXTRACTION_PROVIDER_MODE=mock for local "
            "development until the real client adapter is enabled."
        )
        raise ProviderConfigurationError(msg)


class VertexAIGeminiClaimExtractionClient:
    def __init__(self, model_factory: VertexAIModelFactory) -> None:
        self._model_factory = model_factory

    def extract_claim_drafts(
        self,
        company: Company,
        source_item: SourceItem,
        config: GeminiProviderConfig,
    ) -> list[GeminiClaimDraft]:
        model = self._model_factory(config)
        response = model.generate_content(
            contents=_build_claim_extraction_prompt(company, source_item),
            generation_config={
                "temperature": 0,
                "response_mime_type": "application/json",
            },
        )
        response_text = _extract_response_text(response)
        return _parse_response_payload(response_text)


def build_default_gemini_client(
    config: GeminiProviderConfig,
    import_module: ImportModule = importlib.import_module,
) -> GeminiClaimExtractionClient:
    if not config.project_id:
        return UnavailableGeminiClaimExtractionClient()

    try:
        model_factory = _build_vertex_ai_model_factory(import_module=import_module)
    except (AttributeError, ModuleNotFoundError) as error:
        del error
        return UnavailableGeminiClaimExtractionClient(
            "Gemini claim extraction requires the Vertex AI SDK. Install "
            "google-cloud-aiplatform or switch CLAIM_EXTRACTION_PROVIDER_MODE=mock."
        )

    return VertexAIGeminiClaimExtractionClient(model_factory=model_factory)


class GeminiClaimExtractionProvider:
    provider_name = "gemini-claim-extraction"

    def __init__(
        self,
        client: GeminiClaimExtractionClient,
        config: GeminiProviderConfig | None = None,
    ) -> None:
        self._client = client
        self._config = config or GeminiProviderConfig(
            project_id=None,
            location="us-central1",
            model="gemini-2.5-pro",
        )

    def extract(
        self,
        company: Company,
        source_item: SourceItem,
    ) -> list[Claim]:
        drafts = self._client.extract_claim_drafts(company, source_item, self._config)
        extracted_at = datetime.now(tz=UTC)
        claims: list[Claim] = []

        for index, draft in enumerate(drafts, start=1):
            claims.append(
                Claim(
                    claim_id=f"claim_{source_item.source_item_id}_{index:03d}",
                    company_id=company.company_id,
                    source_item_id=source_item.source_item_id,
                    quarter=source_item.quarter,
                    topic=draft.topic,
                    statement=draft.statement,
                    polarity=draft.polarity,
                    confidence_language=draft.confidence_language,
                    importance_score=draft.importance_score,
                    specificity_score=draft.specificity_score,
                    evidence=[
                        EvidenceRef(
                            evidence_id=f"evidence_{source_item.source_item_id}_{index:03d}",
                            source_item_id=source_item.source_item_id,
                            quote=draft.evidence_quote,
                            url=source_item.url,
                            speaker=_resolve_speaker(source_item, draft.speaker),
                        )
                    ],
                    extracted_at=extracted_at,
                )
            )

        return claims
