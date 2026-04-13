"use client";

import type { ReportType } from "@alphaextract/shared-types";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { useSelector } from "react-redux";

import { OperatorFallbackPanel } from "@/src/components/operator-fallback-panel";
import { getCompanyReport } from "@/src/features/report/api/get-company-report";
import type { RootState } from "@/src/store/store";

function formatTimestamp(timestampMs?: number | null): string | null {
  if (timestampMs === null || timestampMs === undefined) {
    return null;
  }

  const minutes = Math.floor(timestampMs / 60000);
  const seconds = Math.floor((timestampMs % 60000) / 1000);

  return `${minutes}m ${seconds.toString().padStart(2, "0")}s`;
}

function getReportTitle(reportType: ReportType): string {
  return reportType === "pre_earnings" ? "Pre-earnings brief" : "Post-earnings report";
}

export function CompanyReportPage({
  companyId,
  reportType,
}: {
  companyId: string;
  reportType: ReportType;
}) {
  const watchlistEntry = useSelector((state: RootState) =>
    state.watchlist.items.find((item) => item.companyId === companyId),
  );
  const reportQuery = useQuery({
    queryKey: ["company-report", companyId, reportType],
    queryFn: () => getCompanyReport({ companyId, reportType }),
    retry: false,
  });

  if (reportQuery.isLoading) {
    return (
      <main className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-10 lg:px-10">
        <section className="rounded-3xl border border-white/10 bg-slate-950/75 p-8">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Report center</p>
          <h1 className="mt-4 text-3xl font-semibold text-white">Loading report</h1>
          <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-300">
            Pulling the structured research report and evidence appendix for the selected company.
          </p>
        </section>
      </main>
    );
  }

  if (reportQuery.isError || !reportQuery.data) {
    return (
      <main className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-10 lg:px-10">
        <OperatorFallbackPanel
          eyebrow="Report center"
          title="Report unavailable"
          description="The operator surface could not load the requested research report."
          error={reportQuery.error}
          actions={[
            { href: `/dashboard/company/${companyId}`, label: "Back to dossier" },
            { href: `/dashboard/company/${companyId}/live`, label: "Open live console" },
          ]}
        />
      </main>
    );
  }

  const { company, report } = reportQuery.data;
  const reportTitle = getReportTitle(report.report_type);

  return (
    <main className="mx-auto flex min-h-screen max-w-7xl flex-col gap-8 px-6 py-10 lg:px-10">
      <header className="grid gap-6 rounded-3xl border border-white/10 bg-white/5 p-8 shadow-panel lg:grid-cols-[1.35fr_1fr]">
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-3 font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            <span>Report center</span>
            <span>{company.ticker}</span>
            <span>{report.quarter}</span>
          </div>
          <h1 className="text-4xl font-semibold text-white">{company.name}</h1>
          <p className="text-lg font-medium text-electricCyan">{reportTitle}</p>
          <p className="max-w-3xl text-sm leading-7 text-slate-300">{report.executive_summary}</p>

          <div className="flex flex-wrap gap-3 pt-2">
            <Link
              className={`rounded-full border px-4 py-2 text-xs uppercase tracking-[0.16em] transition ${
                report.report_type === "post_earnings"
                  ? "border-electricCyan/60 text-electricCyan"
                  : "border-white/10 text-slate-300 hover:border-electricCyan/40 hover:text-electricCyan"
              }`}
              href={`/dashboard/company/${companyId}/report?type=post_earnings`}
            >
              View post report
            </Link>
            <Link
              className={`rounded-full border px-4 py-2 text-xs uppercase tracking-[0.16em] transition ${
                report.report_type === "pre_earnings"
                  ? "border-electricCyan/60 text-electricCyan"
                  : "border-white/10 text-slate-300 hover:border-electricCyan/40 hover:text-electricCyan"
              }`}
              href={`/dashboard/company/${companyId}/report?type=pre_earnings`}
            >
              View pre brief
            </Link>
            <Link
              className="rounded-full border border-white/10 px-4 py-2 text-xs uppercase tracking-[0.16em] text-slate-300 transition hover:border-electricCyan/40 hover:text-electricCyan"
              href={`/dashboard/company/${companyId}`}
            >
              Back to dossier
            </Link>
          </div>
        </div>

        <aside className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Report stats</p>
          <div className="mt-4 grid gap-4 md:grid-cols-2 lg:grid-cols-1">
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">Sections</p>
              <p className="mt-3 text-3xl font-semibold text-white">{report.sections.length}</p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
                Evidence refs
              </p>
              <p className="mt-3 text-3xl font-semibold text-white">{report.evidence_appendix.length}</p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
                Generated
              </p>
              <p className="mt-3 text-sm leading-7 text-slate-300">
                {new Date(report.generated_at).toLocaleString()}
              </p>
            </div>
          </div>

          {watchlistEntry ? (
            <div className="mt-6 rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
                Watchlist memory
              </p>
              <p className="mt-3 text-sm leading-7 text-slate-300">{watchlistEntry.latestNarrative}</p>
            </div>
          ) : null}
        </aside>
      </header>

      <section className="grid gap-4 md:grid-cols-3">
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6 md:col-span-2">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Executive summary
          </p>
          <p className="mt-4 text-lg leading-8 text-white">{report.executive_summary}</p>
        </article>
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Section index</p>
          <div className="mt-4 space-y-3">
            {report.sections.map((section, index) => (
              <div
                key={section.section_id}
                className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3"
              >
                <p className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
                  {String(index + 1).padStart(2, "0")}
                </p>
                <p className="mt-1 text-sm font-medium text-white">{section.section_id}</p>
              </div>
            ))}
          </div>
        </article>
      </section>

      <section className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
        <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Report sections</p>
        <div className="mt-6 grid gap-4 xl:grid-cols-2">
          {report.sections.map((section) => (
            <article
              key={section.section_id}
              className="rounded-2xl border border-white/10 bg-white/5 p-5"
            >
              <p className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
                {section.section_id}
              </p>
              <h2 className="mt-3 text-xl font-semibold text-white">{section.title}</h2>
              <p className="mt-3 text-sm leading-7 text-slate-300">{section.body}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
        <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
          Evidence appendix
        </p>
        <div className="mt-6 space-y-4">
          {report.evidence_appendix.map((evidence) => (
            <article
              key={evidence.evidence_id}
              className="rounded-2xl border border-white/10 bg-white/5 p-5"
            >
              <p className="text-sm leading-7 text-white">{evidence.quote}</p>
              <div className="mt-3 flex flex-wrap gap-3 font-mono text-xs uppercase tracking-[0.16em] text-slate-500">
                <span>{evidence.source_item_id}</span>
                {evidence.speaker ? <span>{evidence.speaker}</span> : null}
                {evidence.page ? <span>Page {evidence.page}</span> : null}
                {formatTimestamp(evidence.timestamp_ms) ? (
                  <span>{formatTimestamp(evidence.timestamp_ms)}</span>
                ) : null}
              </div>
              {evidence.url ? (
                <a
                  className="mt-4 inline-flex text-sm text-electricCyan transition hover:text-cyan-200"
                  href={evidence.url}
                  rel="noreferrer"
                  target="_blank"
                >
                  Open source
                </a>
              ) : null}
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
