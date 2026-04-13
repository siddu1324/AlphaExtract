import type { CompanyReportResponse, ReportType } from "@alphaextract/shared-types";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { Provider } from "react-redux";

import { CompanyReportPage } from "@/src/features/report/components/company-report-page";
import { store } from "@/src/store/store";

function createResponse(reportType: ReportType = "post_earnings"): CompanyReportResponse {
  return {
    company: {
      company_id: "company_nvda",
      ticker: "NVDA",
      name: "NVIDIA Corporation",
      sector: "Semiconductors",
      primary_exchange: "NASDAQ",
      fiscal_calendar: "JAN",
      watchlist_enabled: true,
    },
    report: {
      report_id: reportType === "post_earnings" ? "report_001" : "report_pre_001",
      company_id: "company_nvda",
      report_type: reportType,
      quarter: reportType === "post_earnings" ? "FY2026-Q1" : "FY2026-Q2",
      generated_at: "2026-04-11T13:40:00Z",
      executive_summary:
        reportType === "post_earnings"
          ? "AI demand remained the dominant management narrative."
          : "Public demand expectations remain elevated.",
      sections: [
        {
          section_id: "executive-summary",
          title: "Executive Summary",
          body:
            reportType === "post_earnings"
              ? "Management leaned into demand durability while preserving some caution."
              : "Pre-earnings positioning remains constructive on AI demand.",
          evidence: [],
        },
        {
          section_id: "what-changed",
          title: reportType === "post_earnings" ? "What Changed This Quarter" : "Emerging Topics",
          body:
            reportType === "post_earnings"
              ? "AI demand references increased and gross margin answers became less specific."
              : "AI demand durability and packaging availability are leading topics.",
          evidence: [],
        },
      ],
      evidence_appendix: [
        {
          evidence_id: "evidence_005",
          source_item_id: "source_q1_call",
          quote: "Demand continues to outstrip our ability to ship capacity.",
          speaker: "Chief Executive Officer",
          timestamp_ms: 812000,
          url: "https://example.com/nvda/fy2026-q1-call",
        },
      ],
      section_ids: ["executive-summary", "what-changed"],
    },
  };
}

function renderWithProviders(reportType: ReportType = "post_earnings") {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });

  return render(
    <Provider store={store}>
      <QueryClientProvider client={queryClient}>
        <CompanyReportPage companyId="company_nvda" reportType={reportType} />
      </QueryClientProvider>
    </Provider>,
  );
}

describe("CompanyReportPage", () => {
  it("renders a loading state while the report payload is resolving", async () => {
    let resolveFetch: ((value: Response | PromiseLike<Response>) => void) | undefined;
    const fetchPromise = new Promise<Response>((resolve) => {
      resolveFetch = resolve;
    });

    vi.stubGlobal("fetch", vi.fn().mockReturnValue(fetchPromise));

    renderWithProviders();

    expect(screen.getByText("Loading report")).toBeInTheDocument();

    resolveFetch?.({
      ok: true,
      json: async () => createResponse(),
    } as Response);

    expect(await screen.findByText("NVIDIA Corporation")).toBeInTheDocument();
  });

  it("renders the post-earnings report with evidence-first sections", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => createResponse(),
      }),
    );

    renderWithProviders();

    expect(await screen.findByText("NVIDIA Corporation")).toBeInTheDocument();
    expect(screen.getByText("Post-earnings report")).toBeInTheDocument();
    expect(screen.getByText("Executive Summary")).toBeInTheDocument();
    expect(
      screen.getByText("Demand continues to outstrip our ability to ship capacity."),
    ).toBeInTheDocument();
  });

  it("renders the pre-earnings brief label when the pre report type is requested", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => createResponse("pre_earnings"),
      }),
    );

    renderWithProviders("pre_earnings");

    expect(await screen.findByText("Pre-earnings brief")).toBeInTheDocument();
    expect(screen.getByText("Emerging Topics")).toBeInTheDocument();
  });

  it("renders a degraded state when the report payload fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({
          error: "Backend report request failed",
          details: "FastAPI is not running on http://127.0.0.1:8000",
        }),
      }),
    );

    renderWithProviders();

    expect(await screen.findByText("Report unavailable")).toBeInTheDocument();
    expect(screen.getByText("FastAPI is not running on http://127.0.0.1:8000")).toBeInTheDocument();
  });
});
