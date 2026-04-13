import { getCompanyReport } from "@/src/features/report/api/get-company-report";

describe("getCompanyReport", () => {
  it("calls the same-origin report proxy with the requested report type", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        company: {
          company_id: "company_nvda",
          ticker: "NVDA",
          name: "NVIDIA Corporation",
          watchlist_enabled: true,
        },
        report: {
          report_id: "report_001",
          company_id: "company_nvda",
          report_type: "post_earnings",
          quarter: "FY2026-Q1",
          generated_at: "2026-02-27T04:10:00Z",
          executive_summary: "AI demand remained the dominant management narrative.",
          sections: [],
          evidence_appendix: [],
          section_ids: [],
        },
      }),
    });

    vi.stubGlobal("fetch", fetchMock);

    await getCompanyReport({
      companyId: "company_nvda",
      reportType: "post_earnings",
    });

    expect(fetchMock).toHaveBeenCalledWith("/api/reports/company/company_nvda?type=post_earnings", {
      cache: "no-store",
    });
  });
});
