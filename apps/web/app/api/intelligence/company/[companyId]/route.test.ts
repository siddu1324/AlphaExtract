import { GET } from "@/app/api/intelligence/company/[companyId]/route";

function jsonResponse(status: number, payload: unknown): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json",
    },
  });
}

describe("company intelligence route", () => {
  it("syncs the claim graph when the graph has not been materialized yet", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(
        jsonResponse(200, {
          company_id: "company_nvda",
          ticker: "NVDA",
          name: "NVIDIA Corporation",
          watchlist_enabled: true,
        }),
      )
      .mockResolvedValueOnce(
        jsonResponse(200, {
          topic_states: [],
        }),
      )
      .mockResolvedValueOnce(
        jsonResponse(200, {
          contradictions: [],
        }),
      )
      .mockResolvedValueOnce(
        jsonResponse(404, {
          detail: "Claim graph for 'company_nvda' was not found.",
        }),
      )
      .mockResolvedValueOnce(
        jsonResponse(200, {
          graph: {
            company_id: "company_nvda",
            store_name: "in-memory-claim-graph-store",
            synced_at: "2026-04-12T00:00:00Z",
            nodes: [],
            edges: [],
            node_count: 0,
            edge_count: 0,
          },
        }),
      );

    vi.stubGlobal("fetch", fetchMock);

    const response = await GET(new Request("http://localhost/api/intelligence/company/company_nvda"), {
      params: Promise.resolve({ companyId: "company_nvda" }),
    });
    const payload = (await response.json()) as {
      graph: {
        company_id: string;
        node_count: number;
      };
    };

    expect(response.status).toBe(200);
    expect(payload.graph.company_id).toBe("company_nvda");
    expect(payload.graph.node_count).toBe(0);
    expect(fetchMock).toHaveBeenNthCalledWith(
      4,
      "http://127.0.0.1:8000/api/v1/graph/company_nvda",
      {
        cache: "no-store",
      },
    );
    expect(fetchMock).toHaveBeenNthCalledWith(
      5,
      "http://127.0.0.1:8000/api/v1/graph/company_nvda/sync",
      {
        method: "POST",
        cache: "no-store",
      },
    );
  });
});
