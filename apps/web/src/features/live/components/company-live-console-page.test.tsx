import type { CompanyLiveConsoleResponse } from "@alphaextract/shared-types";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { act, render, screen } from "@testing-library/react";
import { Provider } from "react-redux";
import { afterEach } from "vitest";

import { CompanyLiveConsolePage } from "@/src/features/live/components/company-live-console-page";
import { store } from "@/src/store/store";

function createResponse(): CompanyLiveConsoleResponse {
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
    session: {
      session_id: "live_company_nvda_fy2026_q1",
      company_id: "company_nvda",
      quarter: "FY2026-Q1",
      status: "simulated_live",
      source_item_id: "source_q1_call",
      source_title: "NVIDIA FY2026 Q1 Earnings Call",
      started_at: "2026-02-26T21:00:00Z",
      event_count: 6,
    },
    claims: [
      {
        claim_id: "claim_001",
        company_id: "company_nvda",
        source_item_id: "source_q1_call",
        quarter: "FY2026-Q1",
        topic: "AI demand",
        statement: "AI demand remains stronger than supply across hyperscale customers.",
        polarity: "positive",
        confidence_language: "assertive",
        importance_score: 0.92,
        specificity_score: 0.77,
        evidence: [
          {
            evidence_id: "evidence_001",
            source_item_id: "source_q1_call",
            quote: "Demand continues to outstrip our ability to ship capacity.",
            speaker: "Chief Executive Officer",
            timestamp_ms: 812000,
            url: "https://example.com/nvda/fy2026-q1-call",
          },
        ],
        extracted_at: "2026-02-26T21:15:00Z",
        evidence_count: 1,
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
        score: 0.64,
        rationale:
          "Management framed supply as easing while the filing still highlights material constraint risk.",
        evidence: [
          {
            evidence_id: "evidence_003",
            source_item_id: "source_q1_call",
            quote: "Supply is improving quarter over quarter.",
            speaker: "Chief Financial Officer",
            timestamp_ms: 1264000,
            url: "https://example.com/nvda/fy2026-q1-call",
          },
        ],
      },
    ],
    tone_events: [
      {
        tone_event_id: "tone_001",
        company_id: "company_nvda",
        source_item_id: "source_q1_call",
        signal_type: "confidence_mismatch",
        speaker: "Chief Financial Officer",
        start_ms: 1286000,
        end_ms: 1290400,
        confidence_score: 0.58,
        note: "Delivery became less stable when discussing gross margin normalization.",
        duration_ms: 4400,
      },
    ],
    qa_hotspots: [
      {
        hotspot_id: "hotspot_001",
        company_id: "company_nvda",
        source_item_id: "source_q1_call",
        topic: "Gross margin",
        hotspot_type: "repeated_concern",
        question_speaker: "Analyst",
        answer_speaker: "Chief Financial Officer",
        significance_score: 0.82,
        concern_count: 3,
        excerpt:
          "Three separate analysts pushed on gross margin durability and packaging capacity.",
        evidence: [
          {
            evidence_id: "evidence_004",
            source_item_id: "source_q1_call",
            quote: "Can you help us understand how packaging costs move from here?",
            speaker: "Analyst",
            timestamp_ms: 1420000,
            url: "https://example.com/nvda/fy2026-q1-call",
          },
        ],
        is_recurring: true,
      },
    ],
    events: [
      {
        event_id: "event_001",
        event_type: "transcript_chunk",
        event_time_ms: 720000,
        title: "Management transcript",
        detail: "Management highlighted sustained AI demand and supply constraints.",
        speaker: null,
        related_ids: ["source_q1_call"],
      },
      {
        event_id: "event_002",
        event_type: "claim",
        event_time_ms: 812000,
        title: "AI demand",
        detail: "AI demand remains stronger than supply across hyperscale customers.",
        speaker: "Chief Executive Officer",
        related_ids: ["claim_001", "source_q1_call"],
      },
      {
        event_id: "event_003",
        event_type: "contradiction",
        event_time_ms: 1264000,
        title: "Supply constraints",
        detail:
          "Management framed supply as easing while the filing still highlights material constraint risk.",
        speaker: "Chief Financial Officer",
        related_ids: ["contradiction_001", "claim_001", "claim_002"],
      },
      {
        event_id: "event_004",
        event_type: "tone_signal",
        event_time_ms: 1286000,
        title: "confidence mismatch",
        detail: "Delivery became less stable when discussing gross margin normalization.",
        speaker: "Chief Financial Officer",
        related_ids: ["tone_001", "source_q1_call"],
      },
      {
        event_id: "event_005",
        event_type: "qa_hotspot",
        event_time_ms: 1420000,
        title: "Gross margin",
        detail: "Three separate analysts pushed on gross margin durability and packaging capacity.",
        speaker: "Chief Financial Officer",
        related_ids: ["hotspot_001", "source_q1_call"],
      },
      {
        event_id: "event_006",
        event_type: "claim",
        event_time_ms: 1480000,
        title: "Packaging",
        detail: "Packaging constraints may continue to pressure lead times.",
        speaker: null,
        related_ids: ["claim_002", "source_q1_10q"],
      },
    ],
  };
}

function renderWithProviders({
  companyId = "company_nvda",
  queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  }),
}: {
  companyId?: string;
  queryClient?: QueryClient;
} = {}) {

  return render(
    <Provider store={store}>
      <QueryClientProvider client={queryClient}>
        <CompanyLiveConsolePage companyId={companyId} />
      </QueryClientProvider>
    </Provider>,
  );
}

afterEach(() => {
  vi.useRealTimers();
});

describe("CompanyLiveConsolePage", () => {
  it("renders a loading state while the live payload is resolving", async () => {
    let resolveFetch: ((value: Response | PromiseLike<Response>) => void) | undefined;
    const fetchPromise = new Promise<Response>((resolve) => {
      resolveFetch = resolve;
    });

    vi.stubGlobal("fetch", vi.fn().mockReturnValue(fetchPromise));

    renderWithProviders();

    expect(screen.getByText("Connecting live console")).toBeInTheDocument();

    resolveFetch?.({
      ok: true,
      json: async () => createResponse(),
    } as Response);

    expect(await screen.findByRole("heading", { name: "Live earnings console" })).toBeInTheDocument();
  });

  it("progressively reveals simulated live events after the payload loads", async () => {
    vi.useFakeTimers();
    const queryClient = new QueryClient({
      defaultOptions: {
        queries: {
          retry: false,
          staleTime: Number.POSITIVE_INFINITY,
        },
      },
    });

    queryClient.setQueryData(["company-live-console", "company_nvda"], createResponse());

    renderWithProviders({ queryClient });

    await act(async () => {
      await Promise.resolve();
      await Promise.resolve();
    });

    expect(screen.getByRole("heading", { name: "Live earnings console" })).toBeInTheDocument();
    expect(
      screen.getByText("Management highlighted sustained AI demand and supply constraints."),
    ).toBeInTheDocument();
    expect(
      screen.queryByText("Delivery became less stable when discussing gross margin normalization."),
    ).not.toBeInTheDocument();

    await act(async () => {
      vi.advanceTimersByTime(5_000);
      await Promise.resolve();
    });

    expect(
      screen.getAllByText("Delivery became less stable when discussing gross margin normalization.")
        .length,
    ).toBeGreaterThan(0);
    expect(
      screen.getAllByText("Three separate analysts pushed on gross margin durability and packaging capacity.")
        .length,
    ).toBeGreaterThan(0);
  });

  it("renders a degraded state when the live payload fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({
          error: "Backend live console request failed",
          details: "FastAPI is not running on http://127.0.0.1:8000",
        }),
      }),
    );

    renderWithProviders();

    expect(await screen.findByText("Live console unavailable")).toBeInTheDocument();
    expect(screen.getByText("FastAPI is not running on http://127.0.0.1:8000")).toBeInTheDocument();
  });
});
