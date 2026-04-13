from datetime import UTC, datetime

from app.adapters.ingestion.base import IngestionAdapterRegistry
from app.domain.models import Company, SourceItem, SourceType
from app.repositories.in_memory import (
    InMemoryCompanyRepository,
    InMemoryIngestionJobRepository,
    InMemorySourceItemRepository,
)
from app.schemas.ingestion import (
    FilingIngestionRequest,
    IngestionJob,
    IngestionJobStatus,
    SocialIngestionRequest,
    TranscriptIngestionRequest,
)
from app.services.errors import ResourceNotFoundError


class IngestionService:
    def __init__(
        self,
        company_repository: InMemoryCompanyRepository,
        job_repository: InMemoryIngestionJobRepository,
        source_item_repository: InMemorySourceItemRepository,
        adapter_registry: IngestionAdapterRegistry,
    ):
        self._company_repository = company_repository
        self._job_repository = job_repository
        self._source_item_repository = source_item_repository
        self._adapter_registry = adapter_registry

    def list_jobs(self) -> list[IngestionJob]:
        return self._job_repository.list()

    def list_source_items(self, company_id: str) -> list[SourceItem]:
        self._require_company(company_id)
        return self._source_item_repository.list_by_company(company_id)

    def queue_transcript(self, request: TranscriptIngestionRequest) -> IngestionJob:
        company = self._require_company(request.company_id)
        source_item = self._adapter_registry.transcript.normalize(company, request)
        return self._queue_job(
            company_id=request.company_id,
            source_type=SourceType.EARNINGS_TRANSCRIPT,
            source_item=source_item,
            adapter_name=self._adapter_registry.transcript.adapter_name,
        )

    def queue_filing(self, request: FilingIngestionRequest) -> IngestionJob:
        company = self._require_company(request.company_id)
        source_item = self._adapter_registry.filing.normalize(company, request)
        return self._queue_job(
            company_id=request.company_id,
            source_type=SourceType.SEC_FILING,
            source_item=source_item,
            adapter_name=self._adapter_registry.filing.adapter_name,
        )

    def queue_social(self, request: SocialIngestionRequest) -> IngestionJob:
        company = self._require_company(request.company_id)
        source_item = self._adapter_registry.social.normalize(company, request)
        return self._queue_job(
            company_id=request.company_id,
            source_type=SourceType.SOCIAL_MEDIA,
            source_item=source_item,
            adapter_name=self._adapter_registry.social.adapter_name,
        )

    def _require_company(self, company_id: str) -> Company:
        company = self._company_repository.get(company_id)
        if company is None:
            msg = f"Company '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return company

    def _queue_job(
        self,
        *,
        company_id: str,
        source_type: SourceType,
        source_item: SourceItem,
        adapter_name: str,
    ) -> IngestionJob:
        self._source_item_repository.put(source_item)
        job = IngestionJob(
            job_id=self._job_repository.next_job_id(),
            company_id=company_id,
            source_type=source_type,
            source_item_id=source_item.source_item_id,
            adapter_name=adapter_name,
            status=IngestionJobStatus.QUEUED,
            created_at=datetime.now(tz=UTC),
            title=source_item.title,
            source_label=source_item.source_label,
            quarter=source_item.quarter,
        )
        return self._job_repository.add(job)
