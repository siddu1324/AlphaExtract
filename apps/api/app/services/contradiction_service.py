from app.domain.models import (
    Claim,
    Company,
    Contradiction,
    ContradictionSeverity,
    ContradictionType,
    NarrativeSide,
)
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
from app.services.errors import ResourceNotFoundError
from app.services.intelligence_utils import (
    claim_narrative_side,
    latest_and_prior_quarters,
    polarity_contradiction_score,
)


class ContradictionService:
    def __init__(
        self,
        company_repository: InMemoryCompanyRepository,
        source_item_repository: InMemorySourceItemRepository,
        claim_repository: InMemoryClaimRepository,
    ):
        self._company_repository = company_repository
        self._source_item_repository = source_item_repository
        self._claim_repository = claim_repository

    def list_contradictions(self, company_id: str) -> list[Contradiction]:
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

        contradictions: list[Contradiction] = []
        contradictions.extend(
            self._build_prior_statement_contradictions(current_claims, prior_claims)
        )
        contradictions.extend(
            self._build_current_vs_filing_contradictions(current_claims, source_items_by_id)
        )
        contradictions.extend(
            self._build_public_vs_management_contradictions(current_claims, source_items_by_id)
        )

        return sorted(
            contradictions,
            key=lambda contradiction: (-contradiction.score, contradiction.contradiction_id),
        )

    def _require_company(self, company_id: str) -> Company:
        company = self._company_repository.get(company_id)
        if company is None:
            msg = f"Company '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return company

    def _build_prior_statement_contradictions(
        self,
        current_claims: list[Claim],
        prior_claims: list[Claim],
    ) -> list[Contradiction]:
        contradictions: list[Contradiction] = []
        for current_claim in current_claims:
            for prior_claim in prior_claims:
                if current_claim.topic != prior_claim.topic:
                    continue
                if not self._is_polarity_conflict(current_claim, prior_claim):
                    continue
                contradictions.append(
                    self._build_contradiction(
                        contradiction_type=ContradictionType.CURRENT_VS_PRIOR_STATEMENT,
                        current_claim=current_claim,
                        reference_claim=prior_claim,
                    )
                )
        return contradictions

    def _build_current_vs_filing_contradictions(
        self,
        current_claims: list[Claim],
        source_items_by_id: dict[str, object],
    ) -> list[Contradiction]:
        management_claims = [
            claim
            for claim in current_claims
            if claim_narrative_side(claim, source_items_by_id) == NarrativeSide.MANAGEMENT
        ]
        filing_claims = [
            claim
            for claim in current_claims
            if claim_narrative_side(claim, source_items_by_id) == NarrativeSide.REGULATORY
        ]
        contradictions: list[Contradiction] = []
        for current_claim in management_claims:
            for filing_claim in filing_claims:
                if current_claim.topic != filing_claim.topic:
                    continue
                if not self._is_polarity_conflict(current_claim, filing_claim):
                    continue
                contradictions.append(
                    self._build_contradiction(
                        contradiction_type=ContradictionType.CURRENT_VS_FILING,
                        current_claim=current_claim,
                        reference_claim=filing_claim,
                    )
                )
        return contradictions

    def _build_public_vs_management_contradictions(
        self,
        current_claims: list[Claim],
        source_items_by_id: dict[str, object],
    ) -> list[Contradiction]:
        management_claims = [
            claim
            for claim in current_claims
            if claim_narrative_side(claim, source_items_by_id) == NarrativeSide.MANAGEMENT
        ]
        market_claims = [
            claim
            for claim in current_claims
            if claim_narrative_side(claim, source_items_by_id) == NarrativeSide.MARKET
        ]
        contradictions: list[Contradiction] = []
        for management_claim in management_claims:
            for market_claim in market_claims:
                if management_claim.topic != market_claim.topic:
                    continue
                if not self._is_polarity_conflict(management_claim, market_claim):
                    continue
                contradictions.append(
                    self._build_contradiction(
                        contradiction_type=ContradictionType.PUBLIC_VS_MANAGEMENT,
                        current_claim=management_claim,
                        reference_claim=market_claim,
                    )
                )
        return contradictions

    def _is_polarity_conflict(self, current_claim: Claim, reference_claim: Claim) -> bool:
        polarity_gap = abs(
            polarity_contradiction_score(current_claim.polarity)
            - polarity_contradiction_score(reference_claim.polarity)
        )
        return polarity_gap >= 1.25

    def _build_contradiction(
        self,
        *,
        contradiction_type: ContradictionType,
        current_claim: Claim,
        reference_claim: Claim,
    ) -> Contradiction:
        polarity_gap = (
            abs(
                polarity_contradiction_score(current_claim.polarity)
                - polarity_contradiction_score(reference_claim.polarity)
            )
            / 2
        )
        specificity_component = (
            current_claim.specificity_score + reference_claim.specificity_score
        ) / 2
        importance_component = (
            current_claim.importance_score + reference_claim.importance_score
        ) / 2
        type_bonus = (
            0.1 if contradiction_type != ContradictionType.CURRENT_VS_PRIOR_STATEMENT else 0.0
        )
        score = round(
            min(
                0.99,
                0.45
                + (0.25 * polarity_gap)
                + (0.15 * specificity_component)
                + (0.15 * importance_component)
                + type_bonus,
            ),
            2,
        )

        if score >= 0.85:
            severity = ContradictionSeverity.HIGH
        elif score >= 0.65:
            severity = ContradictionSeverity.MEDIUM
        else:
            severity = ContradictionSeverity.LOW

        rationale_by_type = {
            ContradictionType.CURRENT_VS_PRIOR_STATEMENT: (
                "Current-quarter commentary conflicts with the prior-quarter "
                "narrative on the same topic."
            ),
            ContradictionType.CURRENT_VS_FILING: (
                "Management commentary conflicts with the same-quarter filing on the same topic."
            ),
            ContradictionType.PUBLIC_VS_MANAGEMENT: (
                "Market narrative diverges from management commentary on the same topic."
            ),
        }

        contradiction_slug = contradiction_type.value
        return Contradiction(
            contradiction_id=(
                f"contradiction_{contradiction_slug}_{current_claim.claim_id}_{reference_claim.claim_id}"
            ),
            company_id=current_claim.company_id,
            topic=current_claim.topic,
            contradiction_type=contradiction_type,
            severity=severity,
            current_claim_id=current_claim.claim_id,
            reference_claim_id=reference_claim.claim_id,
            score=score,
            rationale=rationale_by_type[contradiction_type],
            evidence=[current_claim.evidence[0], reference_claim.evidence[0]],
        )
