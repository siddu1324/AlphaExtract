from app.domain.models import Claim, Company, NarrativeSide, TopicState
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
from app.services.errors import ResourceNotFoundError
from app.services.intelligence_utils import (
    average,
    claim_narrative_side,
    confidence_language_score,
    latest_and_prior_quarters,
    polarity_sentiment_score,
)


class NarrativeDriftService:
    def __init__(
        self,
        company_repository: InMemoryCompanyRepository,
        source_item_repository: InMemorySourceItemRepository,
        claim_repository: InMemoryClaimRepository,
    ):
        self._company_repository = company_repository
        self._source_item_repository = source_item_repository
        self._claim_repository = claim_repository

    def list_topic_states(self, company_id: str) -> list[TopicState]:
        company = self._require_company(company_id)
        claims = self._claim_repository.list_by_company(company.company_id)
        current_quarter, prior_quarter = latest_and_prior_quarters(
            claim.quarter for claim in claims
        )
        if current_quarter is None:
            return []

        source_items_by_id = {
            source_item.source_item_id: source_item
            for source_item in self._source_item_repository.list_by_company(company.company_id)
        }
        current_claims = [claim for claim in claims if claim.quarter == current_quarter]
        prior_claims = [claim for claim in claims if claim.quarter == prior_quarter]
        topics = {claim.topic for claim in current_claims} | {claim.topic for claim in prior_claims}

        topic_states = [
            self._build_topic_state(
                company_id=company.company_id,
                current_quarter=current_quarter,
                topic=topic,
                current_claims=[claim for claim in current_claims if claim.topic == topic],
                prior_claims=[claim for claim in prior_claims if claim.topic == topic],
                source_items_by_id=source_items_by_id,
            )
            for topic in sorted(topics)
        ]
        return sorted(
            topic_states, key=lambda topic_state: (-topic_state.drift_score, topic_state.topic)
        )

    def _require_company(self, company_id: str) -> Company:
        company = self._company_repository.get(company_id)
        if company is None:
            msg = f"Company '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return company

    def _build_topic_state(
        self,
        *,
        company_id: str,
        current_quarter: str,
        topic: str,
        current_claims: list[Claim],
        prior_claims: list[Claim],
        source_items_by_id: dict[str, object],
    ) -> TopicState:
        mention_count = len(current_claims)
        sentiment_score = round(
            average(polarity_sentiment_score(claim.polarity) for claim in current_claims),
            2,
        )
        management_claims = [
            claim
            for claim in current_claims
            if claim_narrative_side(claim, source_items_by_id) == NarrativeSide.MANAGEMENT
        ]
        confidence_claims = management_claims or current_claims
        management_confidence_score = round(
            average(
                confidence_language_score(claim.confidence_language) for claim in confidence_claims
            ),
            2,
        )
        specificity_score = round(
            average(claim.specificity_score for claim in current_claims),
            2,
        )
        omission_signal = bool(prior_claims and not current_claims)

        prior_mention_count = len(prior_claims)
        prior_sentiment_score = average(
            polarity_sentiment_score(claim.polarity) for claim in prior_claims
        )
        prior_management_claims = [
            claim
            for claim in prior_claims
            if claim_narrative_side(claim, source_items_by_id) == NarrativeSide.MANAGEMENT
        ]
        prior_confidence_claims = prior_management_claims or prior_claims
        prior_management_confidence_score = average(
            confidence_language_score(claim.confidence_language)
            for claim in prior_confidence_claims
        )
        prior_specificity_score = average(claim.specificity_score for claim in prior_claims)

        mention_component = abs(mention_count - prior_mention_count) / max(
            1,
            mention_count,
            prior_mention_count,
        )
        sentiment_component = abs(sentiment_score - prior_sentiment_score) / 1.5
        confidence_component = abs(management_confidence_score - prior_management_confidence_score)
        specificity_component = abs(specificity_score - prior_specificity_score)
        omission_component = 1.0 if omission_signal else 0.0
        drift_score = round(
            min(
                1.0,
                (0.08 * mention_component)
                + (0.25 * sentiment_component)
                + (0.25 * confidence_component)
                + (0.37 * specificity_component)
                + (0.11 * omission_component),
            ),
            2,
        )

        return TopicState(
            company_id=company_id,
            quarter=current_quarter,
            topic=topic,
            mention_count=mention_count,
            sentiment_score=sentiment_score,
            management_confidence_score=management_confidence_score,
            specificity_score=specificity_score,
            omission_signal=omission_signal,
            drift_score=drift_score,
        )
