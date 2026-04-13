"use client";

import type { ContradictionSeverity, DriftBand } from "@alphaextract/shared-types";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { useSelector } from "react-redux";

import { OperatorFallbackPanel } from "@/src/components/operator-fallback-panel";
import { getCompanyIntelligence } from "@/src/features/company/api/get-company-intelligence";
import { buildEvidencePanels } from "@/src/features/company/lib/build-evidence-panels";
import type { RootState } from "@/src/store/store";

const driftTone: Record<DriftBand, string> = {
  stable: "text-emerald-300",
  emerging: "text-amber-300",
  shifting: "text-electricCyan",
};

const severityTone: Record<ContradictionSeverity, string> = {
  low: "text-emerald-300",
  medium: "text-amber-300",
  high: "text-rose-300",
};

function humanizeToken(value: string): string {
  return value.replaceAll("_", " ");
}

function formatMetric(value: number): string {
  return value.toFixed(2);
}

export function CompanyIntelligencePage({ companyId }: { companyId: string }) {
  const watchlistEntry = useSelector((state: RootState) =>
    state.watchlist.items.find((item) => item.companyId === companyId),
  );
  const intelligenceQuery = useQuery({
    queryKey: ["company-intelligence", companyId],
    queryFn: () => getCompanyIntelligence(companyId),
    retry: false,
  });

  if (intelligenceQuery.isLoading) {
    return (
      <main className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-10 lg:px-10">
        <section className="rounded-3xl border border-white/10 bg-slate-950/75 p-8">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Dossier</p>
          <h1 className="mt-4 text-3xl font-semibold text-white">Loading company intelligence</h1>
          <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-300">
            Pulling drift, contradiction, and graph evidence for the active research dossier.
          </p>
        </section>
      </main>
    );
  }

  if (intelligenceQuery.isError || !intelligenceQuery.data) {
    return (
      <main className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-10 lg:px-10">
        <OperatorFallbackPanel
          eyebrow="Dossier"
          title="Company intelligence unavailable"
          description="The operator surface could not load the requested dossier."
          error={intelligenceQuery.error}
          actions={[
            { href: "/dashboard", label: "Back to dashboard" },
            { href: `/dashboard/company/${companyId}/live`, label: "Open live console" },
          ]}
        />
      </main>
    );
  }

  const { company, contradictions, graph, topic_states: topicStates } = intelligenceQuery.data;
  const evidencePanels = buildEvidencePanels(graph);

  return (
    <main className="mx-auto flex min-h-screen max-w-7xl flex-col gap-8 px-6 py-10 lg:px-10">
      <header className="grid gap-6 rounded-3xl border border-white/10 bg-white/5 p-8 shadow-panel lg:grid-cols-[1.45fr_1fr]">
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-3 font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            <span>Research dossier</span>
            <span>{company.ticker}</span>
            <span>{company.primary_exchange ?? "Unlisted"}</span>
          </div>
          <h1 className="text-4xl font-semibold text-white">{company.name}</h1>
          <p className="max-w-3xl text-sm leading-7 text-slate-300">
            The dossier combines quarter-over-quarter drift, contradiction pressure, and graph-backed
            evidence so the research team can inspect what changed before the next earnings catalyst.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <Link
              className="rounded-full border border-white/10 px-4 py-2 text-xs uppercase tracking-[0.16em] text-slate-300 transition hover:border-electricCyan/40 hover:text-electricCyan"
              href={`/dashboard/company/${companyId}/report?type=post_earnings`}
            >
              Open report
            </Link>
            <Link
              className="rounded-full border border-white/10 px-4 py-2 text-xs uppercase tracking-[0.16em] text-slate-300 transition hover:border-electricCyan/40 hover:text-electricCyan"
              href={`/dashboard/company/${companyId}/live`}
            >
              Open live console
            </Link>
            <Link
              className="rounded-full border border-white/10 px-4 py-2 text-xs uppercase tracking-[0.16em] text-slate-300 transition hover:border-electricCyan/40 hover:text-electricCyan"
              href="/dashboard"
            >
              Back to dashboard
            </Link>
          </div>
        </div>

        <aside className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Monitoring context
          </p>
          <div className="mt-4 space-y-2 text-sm text-slate-300">
            <p>Sector {company.sector ?? "Unspecified"}</p>
            <p>Fiscal calendar {company.fiscal_calendar ?? "Not set"}</p>
            <p>Graph sync {new Date(graph.synced_at).toLocaleString()}</p>
          </div>
          {watchlistEntry ? (
            <div className="mt-6 rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="font-mono text-xs uppercase tracking-[0.2em] text-slate-500">
                Watchlist memory
              </p>
              <p className="mt-3 text-sm leading-7 text-slate-300">{watchlistEntry.latestNarrative}</p>
            </div>
          ) : null}
        </aside>
      </header>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Tracked topics</p>
          <p className="mt-4 text-4xl font-semibold text-white">{topicStates.length}</p>
        </article>
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Contradiction flags
          </p>
          <p className="mt-4 text-4xl font-semibold text-white">{contradictions.length}</p>
        </article>
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Graph nodes</p>
          <p className="mt-4 text-4xl font-semibold text-white">{graph.node_count}</p>
        </article>
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Graph edges</p>
          <p className="mt-4 text-4xl font-semibold text-white">{graph.edge_count}</p>
        </article>
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <div className="flex items-center justify-between gap-4">
            <div>
              <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
                Narrative drift
              </p>
              <h2 className="mt-3 text-2xl font-semibold text-white">Topic movement</h2>
            </div>
          </div>

          <div className="mt-6 space-y-4">
            {topicStates.map((topicState) => (
              <div
                key={`${topicState.quarter}-${topicState.topic}`}
                className="rounded-2xl border border-white/10 bg-white/5 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h3 className="text-lg font-medium text-white">{topicState.topic}</h3>
                  <span
                    className={`font-mono text-xs uppercase tracking-[0.2em] ${driftTone[topicState.drift_band]}`}
                  >
                    {topicState.drift_band}
                  </span>
                </div>
                <div className="mt-4 grid gap-3 text-sm text-slate-300 md:grid-cols-4">
                  <p>Quarter {topicState.quarter}</p>
                  <p>Drift {formatMetric(topicState.drift_score)}</p>
                  <p>Sentiment {formatMetric(topicState.sentiment_score)}</p>
                  <p>Confidence {formatMetric(topicState.management_confidence_score)}</p>
                </div>
              </div>
            ))}
          </div>
        </article>

        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Contradiction pressure
          </p>
          <h2 className="mt-3 text-2xl font-semibold text-white">Flagged mismatches</h2>
          <div className="mt-6 space-y-4">
            {contradictions.length === 0 ? (
              <p className="rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-300">
                No contradiction flags are active for this company snapshot.
              </p>
            ) : (
              contradictions.map((contradiction) => (
                <div
                  key={contradiction.contradiction_id}
                  className="rounded-2xl border border-white/10 bg-white/5 p-4"
                >
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <h3 className="text-lg font-medium text-white">{contradiction.topic}</h3>
                    <div className="flex flex-wrap items-center gap-3 font-mono text-xs uppercase tracking-[0.18em]">
                      <span className="text-slate-400">
                        {humanizeToken(contradiction.contradiction_type)}
                      </span>
                      <span className={severityTone[contradiction.severity]}>
                        {contradiction.severity}
                      </span>
                    </div>
                  </div>
                  <p className="mt-3 text-sm leading-7 text-slate-300">{contradiction.rationale}</p>
                </div>
              ))
            )}
          </div>
        </article>
      </section>

      <section className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
        <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Evidence graph</p>
        <h2 className="mt-3 text-2xl font-semibold text-white">Claim support map</h2>
        <div className="mt-6 space-y-6">
          {evidencePanels.length === 0 ? (
            <p className="rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-300">
              Graph evidence has not been synced for this company yet.
            </p>
          ) : (
            evidencePanels.map((panel) => (
              <div
                key={panel.topic}
                className="rounded-2xl border border-white/10 bg-white/5 p-5"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h3 className="text-lg font-medium text-white">{panel.topic} evidence chain</h3>
                  <p className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
                    {panel.claimCount} claims · {panel.evidenceCount} evidence refs
                  </p>
                </div>
                <div className="mt-4 space-y-4">
                  {panel.claims.map((claim) => (
                    <article
                      key={claim.claimId}
                      className="rounded-2xl border border-white/10 bg-slate-950/70 p-4"
                    >
                      <p className="text-sm font-medium text-white">{claim.statement}</p>
                      <div className="mt-3 space-y-3">
                        {claim.evidence.map((evidence) => (
                          <div
                            key={evidence.evidenceId}
                            className="rounded-2xl border border-white/10 bg-white/5 p-4"
                          >
                            <p className="text-sm leading-7 text-slate-200">{evidence.quote}</p>
                            {evidence.speaker ? (
                              <p className="mt-2 font-mono text-xs uppercase tracking-[0.16em] text-slate-500">
                                {evidence.speaker}
                              </p>
                            ) : null}
                          </div>
                        ))}
                      </div>
                    </article>
                  ))}
                </div>
              </div>
            ))
          )}
        </div>
      </section>
    </main>
  );
}
