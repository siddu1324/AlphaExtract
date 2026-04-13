from datetime import datetime
from enum import StrEnum

from app.domain.models import DriftBand
from app.schemas.base import ApiSchema


class MonitoringMode(StrEnum):
    MONITOR = "monitor"
    PRE_EARNINGS = "pre_earnings"
    LIVE_EARNINGS = "live_earnings"


class WatchlistEntry(ApiSchema):
    company_id: str
    ticker: str
    name: str
    sector: str | None = None
    monitoring_mode: MonitoringMode
    latest_narrative: str
    last_signal_at: datetime
    alert_count: int
    drift_band: DriftBand
    is_pinned: bool = False


class WatchlistCreateRequest(ApiSchema):
    company_id: str
    monitoring_mode: MonitoringMode
    latest_narrative: str
    last_signal_at: datetime
    alert_count: int
    drift_band: DriftBand
    is_pinned: bool = False


class WatchlistUpdateRequest(ApiSchema):
    monitoring_mode: MonitoringMode | None = None
    latest_narrative: str | None = None
    last_signal_at: datetime | None = None
    alert_count: int | None = None
    drift_band: DriftBand | None = None
    is_pinned: bool | None = None


class WatchlistResponse(ApiSchema):
    watchlist: list[WatchlistEntry]
