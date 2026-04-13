import type {
  Company,
  CompanyReportResponse,
  ReportResponse,
} from "@alphaextract/shared-types";

import { NextResponse } from "next/server";

import { coerceReportType, toBackendReportSegment } from "@/src/features/report/lib/coerce-report-type";
import {
  createProxyErrorResponse,
  fetchBackendJson,
} from "@/src/lib/server/backend-proxy";

const REPORT_RECOVERY_HINT =
  "Verify the FastAPI report endpoints are reachable and the selected company report has been generated.";

export async function GET(
  request: Request,
  context: { params: Promise<{ companyId: string }> },
) {
  const { companyId } = await context.params;
  const { searchParams } = new URL(request.url);
  const reportType = coerceReportType(searchParams.get("type"));
  const reportPath = `/api/v1/reports/${toBackendReportSegment(reportType)}/${companyId}`;

  try {
    const [company, reportPayload] = await Promise.all([
      fetchBackendJson<Company>(`/api/v1/companies/${companyId}`, {
        recoveryHint: REPORT_RECOVERY_HINT,
      }),
      fetchBackendJson<ReportResponse>(reportPath, {
        recoveryHint: REPORT_RECOVERY_HINT,
      }),
    ]);

    const payload: CompanyReportResponse = {
      company,
      report: reportPayload.report,
    };

    return NextResponse.json(payload, { status: 200 });
  } catch (error) {
    return createProxyErrorResponse(error, {
      error: "Backend report request failed",
      upstreamPath: reportPath,
      recoveryHint: REPORT_RECOVERY_HINT,
    });
  }
}
