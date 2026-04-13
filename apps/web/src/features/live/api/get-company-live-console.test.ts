import { getCompanyLiveConsole } from "@/src/features/live/api/get-company-live-console";

describe("getCompanyLiveConsole", () => {
  it("calls the same-origin live console proxy", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        company: {
          company_id: "company_nvda",
          ticker: "NVDA",
          name: "NVIDIA Corporation",
          watchlist_enabled: true,
        },
        session: {
          session_id: "live_company_nvda_fy2026_q1",
          company_id: "company_nvda",
          quarter: "FY2026-Q1",
          status: "simulated_live",
          source_item_id: "source_q1_call",
          source_title: "NVIDIA FY2026 Q1 Earnings Call",
          started_at: "2026-02-26T21:00:00Z",
          event_count: 0,
        },
        claims: [],
        contradictions: [],
        tone_events: [],
        qa_hotspots: [],
        events: [],
      }),
    });

    vi.stubGlobal("fetch", fetchMock);

    await getCompanyLiveConsole("company_nvda");

    expect(fetchMock).toHaveBeenCalledWith("/api/live/company/company_nvda", {
      cache: "no-store",
    });
  });
});
