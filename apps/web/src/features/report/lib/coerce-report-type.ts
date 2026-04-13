import type { ReportType } from "@alphaextract/shared-types";

export function coerceReportType(value?: string | null): ReportType {
  if (value === "pre_earnings" || value === "post_earnings") {
    return value;
  }

  return "post_earnings";
}

export function toBackendReportSegment(reportType: ReportType): string {
  return reportType === "pre_earnings" ? "pre-earnings" : "post-earnings";
}
