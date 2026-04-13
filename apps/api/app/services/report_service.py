from app.domain.models import Report, ReportType
from app.repositories.in_memory import InMemoryReportRepository
from app.services.errors import ResourceNotFoundError


class ReportService:
    def __init__(self, repository: InMemoryReportRepository):
        self._repository = repository

    def get_pre_earnings_report(self, company_id: str) -> Report:
        return self._get_report(company_id, ReportType.PRE_EARNINGS)

    def get_post_earnings_report(self, company_id: str) -> Report:
        return self._get_report(company_id, ReportType.POST_EARNINGS)

    def _get_report(self, company_id: str, report_type: ReportType) -> Report:
        report = self._repository.get(company_id, report_type)
        if report is None:
            msg = f"Report '{report_type.value}' for '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return report
