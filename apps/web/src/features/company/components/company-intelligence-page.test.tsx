import type { CompanyIntelligenceResponse } from "@alphaextract/shared-types";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { Provider } from "react-redux";

import { CompanyIntelligencePage } from "@/src/features/company/components/company-intelligence-page";
import { store } from "@/src/store/store";

function createResponse(): CompanyIntelligenceResponse {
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
    topic_states: [
      {
        company_id: "company_nvda",
        quarter: "FY2026-Q2",
        topic: "AI demand",
        mention_count: 2,
        sentiment_score: 0.75,
        management_confidence_score: 0.85,
        specificity_score: 0.79,
        omission_signal: false,
        drift_score: 0.45,
        drift_band: "emerging",
      },
    ],
    contradictions: [
      {
        contradiction_id: "contradiction_001",
        company_id: "company_nvda",
        topic: "Supply constraints",
        contradiction_type: "current_vs_filing",
        severity: "medium",
        current_claim_id: "claim_001",
        reference_claim_id: "claim_002",
        score: 0.81,
        rationale: "Management commentary conflicts with the same-quarter filing on the same topic.",
        evidence: [
          {
            evidence_id: "evidence_001",
            source_item_id: "source_q2_call",
            quote: "Supply constraints are easing faster than expected.",
            speaker: "Chief Financial Officer",
          },
          {
            evidence_id: "evidence_002",
            source_item_id: "source_q2_filing",
            quote: "Packaging constraints may continue to pressure lead times.",
            page: 28,
          },
        ],
      },
    ],
    graph: {
      company_id: "company_nvda",
      store_name: "in-memory-claim-graph-store",
      synced_at: "2026-04-11T22:30:00Z",
      nodes: [
        {
          node_id: "topic:company_nvda:ai-demand",
          node_type: "topic",
          label: "AI demand",
          attributes: {},
        },
        {
          node_id: "claim:claim_001",
          node_type: "claim",
          label: "AI demand reaccelerated across hyperscalers.",
          attributes: {},
        },
        {
          node_id: "evidence:evidence_001",
          node_type: "evidence",
          label: "Demand continues to outstrip our ability to ship capacity.",
          attributes: {
            speaker: "Chief Executive Officer",
          },
        },
      ],
      edges: [
        {
          edge_id: "edge_claim_topic",
          edge_type: "claim_about_topic",
          source_node_id: "claim:claim_001",
          target_node_id: "topic:company_nvda:ai-demand",
          attributes: {},
        },
        {
          edge_id: "edge_claim_evidence",
          edge_type: "claim_supported_by_evidence",
          source_node_id: "claim:claim_001",
          target_node_id: "evidence:evidence_001",
          attributes: {},
        },
      ],
      node_count: 3,
      edge_count: 2,
    },
  };
}

function renderWithProviders(companyId = "company_nvda") {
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
        <CompanyIntelligencePage companyId={companyId} />
      </QueryClientProvider>
    </Provider>,
  );
}

describe("CompanyIntelligencePage", () => {
  it("renders a loading state while the intelligence payload is resolving", async () => {
    let resolveFetch: ((value: Response | PromiseLike<Response>) => void) | undefined;
    const fetchPromise = new Promise<Response>((resolve) => {
      resolveFetch = resolve;
    });

    vi.stubGlobal("fetch", vi.fn().mockReturnValue(fetchPromise));

    renderWithProviders();

    expect(screen.getByText("Loading company intelligence")).toBeInTheDocument();

    resolveFetch?.({
      ok: true,
      json: async () => createResponse(),
    } as Response);

    expect(await screen.findByText("NVIDIA Corporation")).toBeInTheDocument();
  });

  it("renders the research dossier when the intelligence payload succeeds", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => createResponse(),
      }),
    );

    renderWithProviders();

    expect(await screen.findByText("NVIDIA Corporation")).toBeInTheDocument();
    expect(screen.getByText("AI demand")).toBeInTheDocument();
    expect(screen.getByText("current vs filing")).toBeInTheDocument();
    expect(
      screen.getByText("Demand continues to outstrip our ability to ship capacity."),
    ).toBeInTheDocument();
  });

  it("renders a degraded state when the intelligence payload fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({
          error: "Backend company intelligence failed",
          details: "FastAPI is not running on http://127.0.0.1:8000",
        }),
      }),
    );

    renderWithProviders();

    expect(await screen.findByText("Company intelligence unavailable")).toBeInTheDocument();
    expect(screen.getByText("FastAPI is not running on http://127.0.0.1:8000")).toBeInTheDocument();
  });
});
