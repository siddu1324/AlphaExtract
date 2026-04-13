import re
from collections.abc import Iterable

from app.domain.models import (
    Claim,
    ClaimPolarity,
    ConfidenceLanguage,
    NarrativeSide,
    SourceItem,
)


def quarter_sort_key(quarter: str) -> tuple[int, int, str]:
    match = re.fullmatch(r"FY(\d+)-Q([1-4])", quarter)
    if match is None:
        return (0, 0, quarter)
    return (int(match.group(1)), int(match.group(2)), quarter)


def latest_and_prior_quarters(quarters: Iterable[str]) -> tuple[str | None, str | None]:
    distinct_quarters = sorted(set(quarters), key=quarter_sort_key)
    if not distinct_quarters:
        return (None, None)
    if len(distinct_quarters) == 1:
        return (distinct_quarters[-1], None)
    return (distinct_quarters[-1], distinct_quarters[-2])


def polarity_sentiment_score(polarity: ClaimPolarity) -> float:
    mapping = {
        ClaimPolarity.POSITIVE: 0.75,
        ClaimPolarity.NEGATIVE: -0.75,
        ClaimPolarity.NEUTRAL: 0.0,
        ClaimPolarity.MIXED: 0.15,
    }
    return mapping[polarity]


def polarity_contradiction_score(polarity: ClaimPolarity) -> float:
    mapping = {
        ClaimPolarity.POSITIVE: 1.0,
        ClaimPolarity.NEGATIVE: -1.0,
        ClaimPolarity.NEUTRAL: 0.0,
        ClaimPolarity.MIXED: 0.3,
    }
    return mapping[polarity]


def confidence_language_score(confidence_language: ConfidenceLanguage) -> float:
    mapping = {
        ConfidenceLanguage.ASSERTIVE: 0.85,
        ConfidenceLanguage.CAUTIOUS: 0.4,
        ConfidenceLanguage.QUALIFIED: 0.55,
        ConfidenceLanguage.PROMOTIONAL: 0.9,
    }
    return mapping[confidence_language]


def claim_narrative_side(
    claim: Claim,
    source_items_by_id: dict[str, SourceItem],
) -> NarrativeSide | None:
    source_item = source_items_by_id.get(claim.source_item_id)
    if source_item is None:
        return None
    return source_item.narrative_side


def average(values: Iterable[float]) -> float:
    items = list(values)
    if not items:
        return 0.0
    return sum(items) / len(items)
