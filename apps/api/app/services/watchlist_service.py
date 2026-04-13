from app.repositories.in_memory import InMemoryCompanyRepository, InMemoryWatchlistRepository
from app.schemas.watchlist import WatchlistCreateRequest, WatchlistEntry, WatchlistUpdateRequest
from app.services.errors import ResourceConflictError, ResourceNotFoundError


class WatchlistService:
    def __init__(
        self,
        company_repository: InMemoryCompanyRepository,
        watchlist_repository: InMemoryWatchlistRepository,
    ):
        self._company_repository = company_repository
        self._watchlist_repository = watchlist_repository

    def list_watchlist(self) -> list[WatchlistEntry]:
        return self._watchlist_repository.list()

    def create_entry(self, request: WatchlistCreateRequest) -> WatchlistEntry:
        company = self._company_repository.get(request.company_id)
        if company is None:
            msg = f"Company '{request.company_id}' was not found."
            raise ResourceNotFoundError(msg)

        if self._watchlist_repository.get(request.company_id) is not None:
            msg = f"Watchlist entry for '{request.company_id}' already exists."
            raise ResourceConflictError(msg)

        entry = WatchlistEntry(
            company_id=company.company_id,
            ticker=company.ticker,
            name=company.name,
            sector=company.sector,
            monitoring_mode=request.monitoring_mode,
            latest_narrative=request.latest_narrative,
            last_signal_at=request.last_signal_at,
            alert_count=request.alert_count,
            drift_band=request.drift_band,
            is_pinned=request.is_pinned,
        )

        return self._watchlist_repository.put(entry)

    def update_entry(self, company_id: str, request: WatchlistUpdateRequest) -> WatchlistEntry:
        current = self._watchlist_repository.get(company_id)
        if current is None:
            msg = f"Watchlist entry for '{company_id}' was not found."
            raise ResourceNotFoundError(msg)

        updated_payload = current.model_dump() | request.model_dump(exclude_unset=True)
        updated_entry = WatchlistEntry.model_validate(updated_payload)
        return self._watchlist_repository.put(updated_entry)

    def delete_entry(self, company_id: str) -> None:
        if self._watchlist_repository.get(company_id) is None:
            msg = f"Watchlist entry for '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        self._watchlist_repository.delete(company_id)
