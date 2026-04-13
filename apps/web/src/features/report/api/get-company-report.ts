import type { CompanyReportResponse, ReportType } from "@alphaextract/shared-types";

import { readProxyError } from "@/src/lib/proxy-error";

type GetCompanyReportParams = {
  companyId: string;
  reportType: ReportType;
};

export async function getCompanyReport({
  companyId,
  reportType,
}: GetCompanyReportParams): Promise<CompanyReportResponse> {
  const upstreamPath = `/api/v1/reports/${reportType}/${companyId}`;
  const response = await fetch(`/api/reports/company/${companyId}?type=${reportType}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw await readProxyError(response, {
      fallbackMessage: `Report request failed with status ${response.status}`,
      fallbackUpstreamPath: upstreamPath,
      fallbackRecoveryHint:
        "Verify the FastAPI report endpoints are reachable and the selected company report has been generated.",
    });
  }

  return (await response.json()) as CompanyReportResponse;
}
