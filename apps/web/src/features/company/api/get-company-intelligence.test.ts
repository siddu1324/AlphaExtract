import { getCompanyIntelligence } from "@/src/features/company/api/get-company-intelligence";

describe("getCompanyIntelligence", () => {
  it("calls the same-origin company intelligence proxy", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        company: {
          company_id: "company_nvda",
          ticker: "NVDA",
          name: "NVIDIA Corporation",
          watchlist_enabled: true,
        },
        topic_states: [],
        contradictions: [],
        graph: {
          company_id: "company_nvda",
          store_name: "in-memory-claim-graph-store",
          synced_at: "2026-04-11T22:30:00Z",
          nodes: [],
          edges: [],
          node_count: 0,
          edge_count: 0,
        },
      }),
    });

    vi.stubGlobal("fetch", fetchMock);

    await getCompanyIntelligence("company_nvda");

    expect(fetchMock).toHaveBeenCalledWith("/api/intelligence/company/company_nvda", {
      cache: "no-store",
    });
  });
});
