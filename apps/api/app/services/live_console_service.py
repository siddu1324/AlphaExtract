from app.domain.models import Claim, Company, Contradiction, QAHotspot, SourceItem, ToneEvent
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemoryContradictionRepository,
    InMemoryQAHotspotRepository,
    InMemorySourceItemRepository,
    InMemoryToneEventRepository,
)
from app.schemas.live import (
    LiveConsoleEvent,
    LiveConsoleResponse,
    LiveEventType,
    LiveSession,
    LiveSessionStatus,
)
from app.services.errors import ResourceNotFoundError
from app.services.intelligence_utils import latest_and_prior_quarters


class LiveConsoleService:
    def __init__(
        self,
        company_repository: InMemoryCompanyRepository,
        source_item_repository: InMemorySourceItemRepository,
        claim_repository: InMemoryClaimRepository,
        contradiction_repository: InMemoryContradictionRepository,
        tone_event_repository: InMemoryToneEventRepository,
        qa_hotspot_repository: InMemoryQAHotspotRepository,
    ):
        self._company_repository = company_repository
        self._source_item_repository = source_item_repository
        self._claim_repository = claim_repository
        self._contradiction_repository = contradiction_repository
        self._tone_event_repository = tone_event_repository
        self._qa_hotspot_repository = qa_hotspot_repository

    def get_live_console(self, company_id: str) -> LiveConsoleResponse:
        company = self._require_company(company_id)
        source_items = self._source_item_repository.list_by_company(company.company_id)
        claims = self._claim_repository.list_by_company(company.company_id)
        current_quarter, _ = latest_and_prior_quarters(
            [source_item.quarter for source_item in source_items]
            + [claim.quarter for claim in claims]
        )

        if current_quarter is None:
            msg = f"Live console for '{company_id}' is not available."
            raise ResourceNotFoundError(msg)

        current_source_items = [
            source_item for source_item in source_items if source_item.quarter == current_quarter
        ]
        primary_source = self._select_primary_source(current_source_items)
        current_claims = self._sort_claims(
            [claim for claim in claims if claim.quarter == current_quarter]
        )
        source_items_by_id = {
            source_item.source_item_id: source_item for source_item in current_source_items
        }
        tone_events = sorted(
            [
                tone_event
                for tone_event in self._tone_event_repository.list_by_company(company.company_id)
                if source_items_by_id.get(tone_event.source_item_id) is not None
            ],
            key=lambda tone_event: (tone_event.start_ms, tone_event.tone_event_id),
        )
        qa_hotspots = sorted(
            [
                qa_hotspot
                for qa_hotspot in self._qa_hotspot_repository.list_by_company(company.company_id)
                if source_items_by_id.get(qa_hotspot.source_item_id) is not None
            ],
            key=lambda qa_hotspot: (-qa_hotspot.significance_score, qa_hotspot.hotspot_id),
        )
        contradictions = sorted(
            self._contradiction_repository.list_by_company(company.company_id),
            key=lambda contradiction: (-contradiction.score, contradiction.contradiction_id),
        )
        events = self._build_events(
            primary_source=primary_source,
            claims=current_claims,
            contradictions=contradictions,
            tone_events=tone_events,
            qa_hotspots=qa_hotspots,
        )

        session = LiveSession(
            session_id=f"live_{company.company_id}_{current_quarter.lower().replace('-', '_')}",
            company_id=company.company_id,
            quarter=current_quarter,
            status=LiveSessionStatus.SIMULATED_LIVE,
            source_item_id=primary_source.source_item_id,
            source_title=primary_source.title,
            started_at=primary_source.published_at,
            event_count=len(events),
        )

        return LiveConsoleResponse(
            company=company,
            session=session,
            claims=current_claims,
            contradictions=contradictions,
            tone_events=tone_events,
            qa_hotspots=qa_hotspots,
            events=events,
        )

    def _require_company(self, company_id: str) -> Company:
        company = self._company_repository.get(company_id)
        if company is None:
            msg = f"Company '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return company

    def _select_primary_source(self, source_items: list[SourceItem]) -> SourceItem:
        management_transcripts = [
            source_item
            for source_item in source_items
            if source_item.source_type == "earnings_transcript"
            and source_item.narrative_side == "management"
        ]
        candidates = management_transcripts or source_items
        if not candidates:
            msg = "Live source material was not found for the requested company."
            raise ResourceNotFoundError(msg)
        return sorted(
            candidates,
            key=lambda source_item: (source_item.published_at, source_item.source_item_id),
        )[-1]

    def _sort_claims(self, claims: list[Claim]) -> list[Claim]:
        return sorted(
            claims,
            key=lambda claim: (self._claim_event_time_ms(claim, 0), claim.claim_id),
        )

    def _claim_event_time_ms(self, claim: Claim, fallback_index: int) -> int:
        timestamps = [
            evidence_ref.timestamp_ms
            for evidence_ref in claim.evidence
            if evidence_ref.timestamp_ms is not None
        ]
        if timestamps:
            return min(timestamps)
        return 900_000 + (fallback_index * 60_000)

    def _event_speaker_from_claim(self, claim: Claim) -> str | None:
        for evidence_ref in claim.evidence:
            if evidence_ref.speaker:
                return evidence_ref.speaker
        return None

    def _event_time_from_contradiction(self, fallback_index: int, current_max: int) -> int:
        return current_max + (fallback_index * 45_000)

    def _build_events(
        self,
        *,
        primary_source: SourceItem,
        claims: list[Claim],
        contradictions: list[Contradiction],
        tone_events: list[ToneEvent],
        qa_hotspots: list[QAHotspot],
    ) -> list[LiveConsoleEvent]:
        claim_times = [
            self._claim_event_time_ms(claim, index) for index, claim in enumerate(claims, start=1)
        ]
        earliest_claim_time = min(claim_times, default=780_000)
        transcript_time = max(60_000, earliest_claim_time - 92_000)
        events = [
            LiveConsoleEvent(
                event_id=f"event_transcript_{primary_source.source_item_id}",
                event_type=LiveEventType.TRANSCRIPT_CHUNK,
                event_time_ms=transcript_time,
                title=primary_source.source_label,
                detail=primary_source.content,
                related_ids=[primary_source.source_item_id],
            )
        ]

        for index, claim in enumerate(claims, start=1):
            events.append(
                LiveConsoleEvent(
                    event_id=f"event_claim_{claim.claim_id}",
                    event_type=LiveEventType.CLAIM,
                    event_time_ms=self._claim_event_time_ms(claim, index),
                    title=claim.topic,
                    detail=claim.statement,
                    speaker=self._event_speaker_from_claim(claim),
                    related_ids=[claim.claim_id, claim.source_item_id],
                )
            )

        current_max_time = max((event.event_time_ms for event in events), default=transcript_time)

        for index, contradiction in enumerate(contradictions, start=1):
            timestamps = [
                evidence_ref.timestamp_ms
                for evidence_ref in contradiction.evidence
                if evidence_ref.timestamp_ms is not None
            ]
            events.append(
                LiveConsoleEvent(
                    event_id=f"event_contradiction_{contradiction.contradiction_id}",
                    event_type=LiveEventType.CONTRADICTION,
                    event_time_ms=timestamps[0]
                    if timestamps
                    else self._event_time_from_contradiction(index, current_max_time),
                    title=contradiction.topic,
                    detail=contradiction.rationale,
                    speaker=next(
                        (
                            evidence_ref.speaker
                            for evidence_ref in contradiction.evidence
                            if evidence_ref.speaker is not None
                        ),
                        None,
                    ),
                    related_ids=[
                        contradiction.contradiction_id,
                        contradiction.current_claim_id,
                        contradiction.reference_claim_id,
                    ],
                )
            )

        for tone_event in tone_events:
            events.append(
                LiveConsoleEvent(
                    event_id=f"event_tone_{tone_event.tone_event_id}",
                    event_type=LiveEventType.TONE_SIGNAL,
                    event_time_ms=tone_event.start_ms,
                    title=tone_event.signal_type.value.replace("_", " "),
                    detail=tone_event.note,
                    speaker=tone_event.speaker,
                    related_ids=[tone_event.tone_event_id, tone_event.source_item_id],
                )
            )

        for qa_hotspot in qa_hotspots:
            timestamps = [
                evidence_ref.timestamp_ms
                for evidence_ref in qa_hotspot.evidence
                if evidence_ref.timestamp_ms is not None
            ]
            events.append(
                LiveConsoleEvent(
                    event_id=f"event_hotspot_{qa_hotspot.hotspot_id}",
                    event_type=LiveEventType.QA_HOTSPOT,
                    event_time_ms=timestamps[0] if timestamps else current_max_time + 180_000,
                    title=qa_hotspot.topic,
                    detail=qa_hotspot.excerpt,
                    speaker=qa_hotspot.answer_speaker,
                    related_ids=[qa_hotspot.hotspot_id, qa_hotspot.source_item_id],
                )
            )

        return sorted(events, key=lambda event: (event.event_time_ms, event.event_id))
