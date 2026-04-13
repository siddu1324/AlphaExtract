from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    computed_field,
    field_validator,
    model_validator,
)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SourceType(StrEnum):
    EARNINGS_AUDIO = "earnings_audio"
    EARNINGS_TRANSCRIPT = "earnings_transcript"
    SEC_FILING = "sec_filing"
    NEWS = "news"
    SOCIAL_MEDIA = "social_media"


class NarrativeSide(StrEnum):
    MANAGEMENT = "management"
    MARKET = "market"
    REGULATORY = "regulatory"
    ANALYST = "analyst"


class ClaimPolarity(StrEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


class ConfidenceLanguage(StrEnum):
    ASSERTIVE = "assertive"
    CAUTIOUS = "cautious"
    QUALIFIED = "qualified"
    PROMOTIONAL = "promotional"


class DriftBand(StrEnum):
    STABLE = "stable"
    EMERGING = "emerging"
    SHIFTING = "shifting"


class ContradictionType(StrEnum):
    CURRENT_VS_PRIOR_STATEMENT = "current_vs_prior_statement"
    CURRENT_VS_FILING = "current_vs_filing"
    PUBLIC_VS_MANAGEMENT = "public_vs_management"


class ContradictionSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ToneSignalType(StrEnum):
    HESITATION = "hesitation"
    PACE_SHIFT = "pace_shift"
    PAUSE_CLUSTER = "pause_cluster"
    DELIVERY_INSTABILITY = "delivery_instability"
    CONFIDENCE_MISMATCH = "confidence_mismatch"


class QAHotspotType(StrEnum):
    EVASIVE_ANSWER = "evasive_answer"
    VAGUE_ANSWER = "vague_answer"
    REPEATED_CONCERN = "repeated_concern"
    NEW_ISSUE = "new_issue"


class ReportType(StrEnum):
    PRE_EARNINGS = "pre_earnings"
    POST_EARNINGS = "post_earnings"


class EvidenceRef(StrictModel):
    evidence_id: str
    source_item_id: str
    quote: str
    url: HttpUrl | None = None
    speaker: str | None = None
    page: int | None = Field(default=None, ge=1)
    timestamp_ms: int | None = Field(default=None, ge=0)


class Company(StrictModel):
    company_id: str
    ticker: str
    name: str
    sector: str | None = None
    primary_exchange: str | None = None
    fiscal_calendar: str | None = None
    watchlist_enabled: bool = True

    @field_validator("ticker")
    @classmethod
    def normalize_ticker(cls, value: str) -> str:
        return value.upper()


class SourceItem(StrictModel):
    source_item_id: str
    company_id: str
    source_type: SourceType
    title: str
    published_at: datetime
    quarter: str
    source_label: str
    url: HttpUrl | None = None
    external_id: str
    narrative_side: NarrativeSide
    content: str
    metadata: dict[str, object] = Field(default_factory=dict)

    @computed_field
    @property
    def source_key(self) -> str:
        return f"{self.source_type.value}:{self.external_id}"


class Claim(StrictModel):
    claim_id: str
    company_id: str
    source_item_id: str
    quarter: str
    topic: str
    statement: str
    polarity: ClaimPolarity
    confidence_language: ConfidenceLanguage
    importance_score: float = Field(ge=0.0, le=1.0)
    specificity_score: float = Field(ge=0.0, le=1.0)
    evidence: list[EvidenceRef] = Field(min_length=1)
    extracted_at: datetime

    @computed_field
    @property
    def evidence_count(self) -> int:
        return len(self.evidence)


class TopicState(StrictModel):
    company_id: str
    quarter: str
    topic: str
    mention_count: int = Field(ge=0)
    sentiment_score: float = Field(ge=-1.0, le=1.0)
    management_confidence_score: float = Field(ge=0.0, le=1.0)
    specificity_score: float = Field(ge=0.0, le=1.0)
    omission_signal: bool = False
    drift_score: float = Field(ge=0.0, le=1.0)

    @computed_field
    @property
    def drift_band(self) -> DriftBand:
        if self.drift_score >= 0.6:
            return DriftBand.SHIFTING
        if self.drift_score >= 0.25:
            return DriftBand.EMERGING
        return DriftBand.STABLE


class Contradiction(StrictModel):
    contradiction_id: str
    company_id: str
    topic: str
    contradiction_type: ContradictionType
    severity: ContradictionSeverity
    current_claim_id: str
    reference_claim_id: str
    score: float = Field(ge=0.0, le=1.0)
    rationale: str
    evidence: list[EvidenceRef] = Field(min_length=1)


class ToneEvent(StrictModel):
    tone_event_id: str
    company_id: str
    source_item_id: str
    signal_type: ToneSignalType
    speaker: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    confidence_score: float = Field(ge=0.0, le=1.0)
    note: str

    @model_validator(mode="after")
    def validate_time_window(self) -> ToneEvent:
        if self.end_ms < self.start_ms:
            msg = "end_ms must be greater than or equal to start_ms"
            raise ValueError(msg)
        return self

    @computed_field
    @property
    def duration_ms(self) -> int:
        return self.end_ms - self.start_ms


class QAHotspot(StrictModel):
    hotspot_id: str
    company_id: str
    source_item_id: str
    topic: str
    hotspot_type: QAHotspotType
    question_speaker: str
    answer_speaker: str
    significance_score: float = Field(ge=0.0, le=1.0)
    concern_count: int = Field(ge=1)
    excerpt: str
    evidence: list[EvidenceRef] = Field(min_length=1)

    @computed_field
    @property
    def is_recurring(self) -> bool:
        return self.concern_count > 1


class ReportSection(StrictModel):
    section_id: str
    title: str
    body: str
    evidence: list[EvidenceRef] = Field(default_factory=list)


class Report(StrictModel):
    report_id: str
    company_id: str
    report_type: ReportType
    quarter: str
    generated_at: datetime
    executive_summary: str
    sections: list[ReportSection] = Field(min_length=1)
    evidence_appendix: list[EvidenceRef] = Field(min_length=1)

    @computed_field
    @property
    def section_ids(self) -> list[str]:
        return [section.section_id for section in self.sections]
