from app.domain.models import (
    Claim,
    Company,
    Contradiction,
    QAHotspot,
    Report,
    SourceItem,
    ToneEvent,
    TopicState,
)
from app.schemas.base import ApiSchema


class CompaniesResponse(ApiSchema):
    companies: list[Company]


class SourceItemsResponse(ApiSchema):
    company_id: str
    source_items: list[SourceItem]


class ClaimsResponse(ApiSchema):
    company_id: str
    claims: list[Claim]


class TopicStatesResponse(ApiSchema):
    company_id: str
    topic_states: list[TopicState]


class ContradictionsResponse(ApiSchema):
    company_id: str
    contradictions: list[Contradiction]


class ToneEventsResponse(ApiSchema):
    company_id: str
    tone_events: list[ToneEvent]


class QAHotspotsResponse(ApiSchema):
    company_id: str
    qa_hotspots: list[QAHotspot]


class ReportResponse(ApiSchema):
    report: Report


class CompanyNarrativeSnapshotResponse(ApiSchema):
    company: Company
    source_items: list[SourceItem]
    claims: list[Claim]
    topic_states: list[TopicState]
    contradictions: list[Contradiction]
    tone_events: list[ToneEvent]
    qa_hotspots: list[QAHotspot]
    report: Report
