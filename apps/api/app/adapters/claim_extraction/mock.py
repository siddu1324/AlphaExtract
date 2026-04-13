from __future__ import annotations

import re
from datetime import UTC, datetime

from app.domain.models import (
    Claim,
    ClaimPolarity,
    Company,
    ConfidenceLanguage,
    EvidenceRef,
    SourceItem,
)


def _split_sentences(content: str) -> list[str]:
    segments = [
        segment.strip() for segment in re.split(r"(?<=[.!?])\s+", content) if segment.strip()
    ]
    return segments or [content.strip()]


def _infer_topic(sentence: str) -> str:
    normalized = sentence.lower()
    if "margin" in normalized:
        return "Gross margin"
    if any(keyword in normalized for keyword in ["ai", "hyperscaler", "demand"]):
        return "AI demand"
    if any(keyword in normalized for keyword in ["supply", "packaging", "constraint", "lead time"]):
        return "Supply constraints"
    return "Management commentary"


def _infer_polarity(sentence: str) -> ClaimPolarity:
    normalized = sentence.lower()
    positive_hits = sum(
        keyword in normalized
        for keyword in ["strong", "accelerat", "improv", "durable", "outstrip", "upside"]
    )
    negative_hits = sum(
        keyword in normalized
        for keyword in ["decline", "pressure", "elevated", "constraint", "risk", "bottleneck"]
    )

    if positive_hits and negative_hits:
        return ClaimPolarity.MIXED
    if positive_hits:
        return ClaimPolarity.POSITIVE
    if negative_hits:
        return ClaimPolarity.NEGATIVE
    return ClaimPolarity.NEUTRAL


def _infer_confidence_language(sentence: str) -> ConfidenceLanguage:
    normalized = sentence.lower()
    if any(keyword in normalized for keyword in ["may", "could", "likely", "expect", "anticipate"]):
        return ConfidenceLanguage.QUALIFIED
    if any(keyword in normalized for keyword in ["monitor", "watch", "uncertain"]):
        return ConfidenceLanguage.CAUTIOUS
    if any(keyword in normalized for keyword in ["industry-leading", "best-in-class", "unmatched"]):
        return ConfidenceLanguage.PROMOTIONAL
    return ConfidenceLanguage.ASSERTIVE


def _resolve_speaker(source_item: SourceItem) -> str | None:
    speakers = source_item.metadata.get("speakers")
    if isinstance(speakers, list) and speakers:
        primary_speaker = speakers[0]
        if isinstance(primary_speaker, str):
            return primary_speaker
    return None


class MockClaimExtractionProvider:
    provider_name = "mock-claim-extraction"

    def extract(
        self,
        company: Company,
        source_item: SourceItem,
    ) -> list[Claim]:
        claims: list[Claim] = []
        sentences = _split_sentences(source_item.content)
        speaker = _resolve_speaker(source_item)
        extracted_at = datetime.now(tz=UTC)

        for index, sentence in enumerate(sentences, start=1):
            importance_score = min(0.95, 0.55 + (len(sentence.split()) / 40))
            specificity_score = min(0.9, 0.45 + (len(sentence.split()) / 30))
            claims.append(
                Claim(
                    claim_id=f"claim_{source_item.source_item_id}_{index:03d}",
                    company_id=company.company_id,
                    source_item_id=source_item.source_item_id,
                    quarter=source_item.quarter,
                    topic=_infer_topic(sentence),
                    statement=sentence,
                    polarity=_infer_polarity(sentence),
                    confidence_language=_infer_confidence_language(sentence),
                    importance_score=importance_score,
                    specificity_score=specificity_score,
                    evidence=[
                        EvidenceRef(
                            evidence_id=f"evidence_{source_item.source_item_id}_{index:03d}",
                            source_item_id=source_item.source_item_id,
                            quote=sentence,
                            url=source_item.url,
                            speaker=speaker,
                        )
                    ],
                    extracted_at=extracted_at,
                )
            )

        return claims
