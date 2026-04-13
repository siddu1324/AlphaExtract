from collections.abc import Iterable
from itertools import count

from app.domain.models import (
    Claim,
    Company,
    Contradiction,
    QAHotspot,
    Report,
    ReportType,
    SourceItem,
    ToneEvent,
)
from app.schemas.ingestion import IngestionJob
from app.schemas.watchlist import WatchlistEntry


class InMemoryCompanyRepository:
    def __init__(self, companies: Iterable[Company]):
        self._companies = {company.company_id: company for company in companies}

    def list(self) -> list[Company]:
        return list(self._companies.values())

    def get(self, company_id: str) -> Company | None:
        return self._companies.get(company_id)

    def put(self, company: Company) -> Company:
        self._companies[company.company_id] = company
        return company

    def delete(self, company_id: str) -> None:
        self._companies.pop(company_id, None)


class InMemoryWatchlistRepository:
    def __init__(self, entries: Iterable[WatchlistEntry]):
        self._entries = {entry.company_id: entry for entry in entries}

    def list(self) -> list[WatchlistEntry]:
        return list(self._entries.values())

    def get(self, company_id: str) -> WatchlistEntry | None:
        return self._entries.get(company_id)

    def put(self, entry: WatchlistEntry) -> WatchlistEntry:
        self._entries[entry.company_id] = entry
        return entry

    def delete(self, company_id: str) -> None:
        self._entries.pop(company_id, None)


class InMemoryIngestionJobRepository:
    def __init__(self) -> None:
        self._jobs: list[IngestionJob] = []
        self._counter = count(1)

    def list(self) -> list[IngestionJob]:
        return list(self._jobs)

    def next_job_id(self) -> str:
        return f"ingestion_{next(self._counter):03d}"

    def add(self, job: IngestionJob) -> IngestionJob:
        self._jobs.append(job)
        return job


class InMemorySourceItemRepository:
    def __init__(self, source_items: Iterable[SourceItem]):
        self._source_items = {
            source_item.source_item_id: source_item for source_item in source_items
        }

    def get(self, source_item_id: str) -> SourceItem | None:
        return self._source_items.get(source_item_id)

    def list_by_company(self, company_id: str) -> list[SourceItem]:
        return [
            source_item
            for source_item in self._source_items.values()
            if source_item.company_id == company_id
        ]

    def put(self, source_item: SourceItem) -> SourceItem:
        self._source_items[source_item.source_item_id] = source_item
        return source_item


class InMemoryClaimRepository:
    def __init__(self, claims: Iterable[Claim]):
        self._claims = {claim.claim_id: claim for claim in claims}

    def list_by_company(self, company_id: str) -> list[Claim]:
        return [claim for claim in self._claims.values() if claim.company_id == company_id]

    def put_many(self, claims: Iterable[Claim]) -> list[Claim]:
        stored_claims: list[Claim] = []
        for claim in claims:
            self._claims[claim.claim_id] = claim
            stored_claims.append(claim)
        return stored_claims


class InMemoryToneEventRepository:
    def __init__(self, tone_events: Iterable[ToneEvent]):
        self._tone_events = {tone_event.tone_event_id: tone_event for tone_event in tone_events}

    def list_by_company(self, company_id: str) -> list[ToneEvent]:
        return [
            tone_event
            for tone_event in self._tone_events.values()
            if tone_event.company_id == company_id
        ]


class InMemoryQAHotspotRepository:
    def __init__(self, qa_hotspots: Iterable[QAHotspot]):
        self._qa_hotspots = {qa_hotspot.hotspot_id: qa_hotspot for qa_hotspot in qa_hotspots}

    def list_by_company(self, company_id: str) -> list[QAHotspot]:
        return [
            qa_hotspot
            for qa_hotspot in self._qa_hotspots.values()
            if qa_hotspot.company_id == company_id
        ]


class InMemoryContradictionRepository:
    def __init__(self, contradictions: Iterable[Contradiction]):
        self._contradictions = {
            contradiction.contradiction_id: contradiction for contradiction in contradictions
        }

    def list_by_company(self, company_id: str) -> list[Contradiction]:
        return [
            contradiction
            for contradiction in self._contradictions.values()
            if contradiction.company_id == company_id
        ]


class InMemoryReportRepository:
    def __init__(self, reports: Iterable[Report]):
        self._reports = {(report.company_id, report.report_type): report for report in reports}

    def get(self, company_id: str, report_type: ReportType) -> Report | None:
        return self._reports.get((company_id, report_type))
