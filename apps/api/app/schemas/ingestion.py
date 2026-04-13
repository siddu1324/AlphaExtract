from datetime import datetime
from enum import StrEnum

from app.domain.models import SourceType
from app.schemas.base import ApiSchema


class IngestionJobStatus(StrEnum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETE = "complete"
    FAILED = "failed"


class IngestionJob(ApiSchema):
    job_id: str
    company_id: str
    source_type: SourceType
    source_item_id: str
    adapter_name: str
    status: IngestionJobStatus
    created_at: datetime
    title: str
    source_label: str
    quarter: str | None = None


class TranscriptIngestionRequest(ApiSchema):
    company_id: str
    title: str
    quarter: str
    content: str
    source_label: str | None = None
    published_at: datetime | None = None


class FilingIngestionRequest(ApiSchema):
    company_id: str
    title: str
    quarter: str
    filing_type: str
    content: str
    source_label: str | None = None
    published_at: datetime | None = None


class SocialIngestionRequest(ApiSchema):
    company_id: str
    title: str
    source_label: str
    content: str
    quarter: str | None = None
    published_at: datetime | None = None


class IngestionJobResponse(ApiSchema):
    job: IngestionJob


class IngestionJobsResponse(ApiSchema):
    jobs: list[IngestionJob]
