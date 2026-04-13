import { coerceReportType } from "@/src/features/report/lib/coerce-report-type";

describe("coerceReportType", () => {
  it("defaults to post earnings when no type is provided", () => {
    expect(coerceReportType()).toBe("post_earnings");
  });

  it("returns the requested supported type", () => {
    expect(coerceReportType("pre_earnings")).toBe("pre_earnings");
    expect(coerceReportType("post_earnings")).toBe("post_earnings");
  });

  it("falls back to post earnings for unsupported values", () => {
    expect(coerceReportType("weekly_report")).toBe("post_earnings");
  });
});
