import json
from types import SimpleNamespace

import pytest

from app.adapters.claim_extraction.gemini import (
    GeminiClaimDraft,
    GeminiProviderConfig,
    UnavailableGeminiClaimExtractionClient,
    VertexAIGeminiClaimExtractionClient,
    build_default_gemini_client,
)
from app.adapters.claim_extraction.registry import build_claim_extraction_provider
from app.core.config import Settings
from app.domain.models import ClaimPolarity, ConfidenceLanguage
from app.services.errors import ProviderConfigurationError
from tests.test_claim_extraction_adapters import build_company, build_source_item


class FakeVertexModel:
    def __init__(self, response_text: str) -> None:
        self._response_text = response_text
        self.calls: list[dict[str, object]] = []

    def generate_content(
        self,
        contents: str,
        generation_config: dict[str, object],
    ) -> SimpleNamespace:
        self.calls.append(
            {
                "contents": contents,
                "generation_config": generation_config,
            }
        )
        return SimpleNamespace(text=self._response_text)


def test_vertex_ai_gemini_claim_extraction_client_normalizes_json_response_to_drafts() -> None:
    model = FakeVertexModel(
        json.dumps(
            {
                "claims": [
                    {
                        "topic": "AI demand",
                        "statement": "AI demand remains strong across hyperscalers.",
                        "polarity": "positive",
                        "confidence_language": "assertive",
                        "importance_score": 0.84,
                        "specificity_score": 0.72,
                        "evidence_quote": "AI demand remains strong across hyperscalers.",
                        "speaker": "Chief Executive Officer",
                    }
                ]
            }
        )
    )
    client = VertexAIGeminiClaimExtractionClient(model_factory=lambda config: model)

    drafts = client.extract_claim_drafts(
        build_company(),
        build_source_item(),
        GeminiProviderConfig(
            project_id="alphaextract-live",
            location="us-central1",
            model="gemini-2.5-pro",
        ),
    )

    assert drafts == [
        GeminiClaimDraft(
            topic="AI demand",
            statement="AI demand remains strong across hyperscalers.",
            polarity=ClaimPolarity.POSITIVE,
            confidence_language=ConfidenceLanguage.ASSERTIVE,
            importance_score=0.84,
            specificity_score=0.72,
            evidence_quote="AI demand remains strong across hyperscalers.",
            speaker="Chief Executive Officer",
        )
    ]
    assert model.calls[0]["generation_config"] == {
        "temperature": 0,
        "response_mime_type": "application/json",
    }
    assert "NVIDIA Corporation" in str(model.calls[0]["contents"])
    assert "FY2026-Q2" in str(model.calls[0]["contents"])


def test_vertex_ai_gemini_claim_extraction_client_raises_clear_error_for_invalid_json() -> None:
    model = FakeVertexModel("not-json")
    client = VertexAIGeminiClaimExtractionClient(model_factory=lambda config: model)

    with pytest.raises(ProviderConfigurationError, match="valid JSON"):
        client.extract_claim_drafts(
            build_company(),
            build_source_item(),
            GeminiProviderConfig(
                project_id="alphaextract-live",
                location="us-central1",
                model="gemini-2.5-pro",
            ),
        )


def test_build_default_gemini_client_returns_unavailable_client_when_vertex_sdk_missing() -> None:
    config = GeminiProviderConfig(
        project_id="alphaextract-live",
        location="us-central1",
        model="gemini-2.5-pro",
    )

    def fake_import_module(module_name: str) -> object:
        raise ModuleNotFoundError(module_name)

    client = build_default_gemini_client(config, import_module=fake_import_module)

    assert isinstance(client, UnavailableGeminiClaimExtractionClient)
    with pytest.raises(ProviderConfigurationError, match="google-cloud-aiplatform"):
        client.extract_claim_drafts(build_company(), build_source_item(), config)


class FakeRuntimeGeminiClient:
    def __init__(self) -> None:
        self.received_config: GeminiProviderConfig | None = None

    def extract_claim_drafts(
        self,
        company,
        source_item,
        config: GeminiProviderConfig,
    ) -> list[GeminiClaimDraft]:
        del company, source_item
        self.received_config = config
        return [
            GeminiClaimDraft(
                topic="AI demand",
                statement="AI demand remains strong across hyperscalers.",
                polarity=ClaimPolarity.POSITIVE,
                confidence_language=ConfidenceLanguage.ASSERTIVE,
                importance_score=0.84,
                specificity_score=0.72,
                evidence_quote="AI demand remains strong across hyperscalers.",
            )
        ]


def test_build_claim_extraction_provider_uses_default_gemini_runtime_builder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime_client = FakeRuntimeGeminiClient()

    def fake_build_default_gemini_client(config: GeminiProviderConfig) -> FakeRuntimeGeminiClient:
        runtime_client.received_config = config
        return runtime_client

    monkeypatch.setattr(
        "app.adapters.claim_extraction.registry.build_default_gemini_client",
        fake_build_default_gemini_client,
    )
    settings = Settings(
        _env_file=None,
        claim_extraction_provider_mode="gemini",
        gemini_project_id="alphaextract-live",
        gemini_location="us-central1",
        gemini_model="gemini-2.5-pro",
    )

    provider = build_claim_extraction_provider(mode="gemini", settings=settings)
    claims = provider.extract(build_company(), build_source_item())

    assert runtime_client.received_config == GeminiProviderConfig(
        project_id="alphaextract-live",
        location="us-central1",
        model="gemini-2.5-pro",
    )
    assert len(claims) == 1
    assert claims[0].topic == "AI demand"
