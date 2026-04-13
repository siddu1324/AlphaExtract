from datetime import datetime
from enum import StrEnum

from pydantic import Field

from app.domain.models import Claim, Company, Contradiction, QAHotspot, ToneEvent
from app.schemas.base import ApiSchema


class LiveSessionStatus(StrEnum):
    SIMULATED_LIVE = "simulated_live"
    COMPLETE = "complete"


class LiveEventType(StrEnum):
    TRANSCRIPT_CHUNK = "transcript_chunk"
    CLAIM = "claim"
    CONTRADICTION = "contradiction"
    QA_HOTSPOT = "qa_hotspot"
    TONE_SIGNAL = "tone_signal"


class LiveSession(ApiSchema):
    session_id: str
    company_id: str
    quarter: str
    status: LiveSessionStatus
    source_item_id: str
    source_title: str
    started_at: datetime
    event_count: int = Field(ge=0)


class LiveConsoleEvent(ApiSchema):
    event_id: str
    event_type: LiveEventType
    event_time_ms: int = Field(ge=0)
    title: str
    detail: str
    speaker: str | None = None
    related_ids: list[str] = Field(default_factory=list)


class LiveConsoleResponse(ApiSchema):
    company: Company
    session: LiveSession
    claims: list[Claim]
    contradictions: list[Contradiction]
    tone_events: list[ToneEvent]
    qa_hotspots: list[QAHotspot]
    events: list[LiveConsoleEvent]
