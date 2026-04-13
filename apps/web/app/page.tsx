import Link from "next/link";

import { ApiHealthCard } from "@/src/features/health/components/api-health-card";

const operatingLanes = [
  "Day-to-day watchlist monitoring",
  "Pre-earnings narrative brief generation",
  "Live earnings contradiction and Q&A detection",
  "Post-earnings evidence-first report assembly",
];

export default function HomePage() {
  return (
    <main className="relative overflow-hidden">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(86,214,255,0.18),_transparent_35%),radial-gradient(circle_at_bottom_right,_rgba(251,191,36,0.14),_transparent_30%)]" />
      <section className="relative mx-auto flex min-h-screen max-w-7xl flex-col gap-10 px-6 py-12 lg:px-10">
        <header className="grid gap-8 rounded-3xl border border-white/10 bg-white/5 p-8 shadow-panel backdrop-blur lg:grid-cols-[1.6fr_1fr]">
          <div className="space-y-6">
            <div className="inline-flex w-fit items-center rounded-full border border-electricCyan/30 bg-electricCyan/10 px-4 py-2 text-xs font-medium uppercase tracking-[0.28em] text-electricCyan">
              AlphaExtract Live
            </div>
            <div className="space-y-4">
              <h1 className="max-w-4xl text-4xl font-semibold tracking-tight text-white sm:text-5xl">
                Narrative intelligence for the quarters that move the market.
              </h1>
              <p className="max-w-3xl text-base leading-8 text-slate-300 sm:text-lg">
                A research workflow surface for monitoring official claims, public pressure,
                contradiction flags, tone shifts, and quarter-over-quarter topic drift.
              </p>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              {operatingLanes.map((lane) => (
                <div
                  key={lane}
                  className="rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-4 text-sm text-slate-200"
                >
                  {lane}
                </div>
              ))}
            </div>
            <div className="flex flex-wrap gap-3">
              <Link
                className="rounded-2xl bg-electricCyan px-5 py-3 text-sm font-semibold text-slateNight transition hover:brightness-110"
                href="/login"
              >
                Open analyst login
              </Link>
              <Link
                className="rounded-2xl border border-white/10 px-5 py-3 text-sm font-semibold text-white transition hover:border-electricCyan/40 hover:text-electricCyan"
                href="/dashboard"
              >
                Open dashboard
              </Link>
            </div>
          </div>
          <ApiHealthCard />
        </header>

        <section className="grid gap-4 md:grid-cols-3">
          <article className="rounded-3xl border border-white/10 bg-slate-950/70 p-6">
            <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
              Workflow Surface
            </p>
            <h2 className="mt-3 text-lg font-semibold text-white">Evidence-first UX</h2>
            <p className="mt-3 text-sm leading-7 text-slate-300">
              The frontend is bootstrapped for live API status, structured report panels, and
              provenance-heavy research views.
            </p>
          </article>
          <article className="rounded-3xl border border-white/10 bg-slate-950/70 p-6">
            <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
              Backend Shape
            </p>
            <h2 className="mt-3 text-lg font-semibold text-white">Versioned API skeleton</h2>
            <p className="mt-3 text-sm leading-7 text-slate-300">
              FastAPI is organized behind explicit routers, typed settings, and response models so
              future agents and graph services slot in cleanly.
            </p>
          </article>
          <article className="rounded-3xl border border-white/10 bg-slate-950/70 p-6">
            <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
              Quality Bar
            </p>
            <h2 className="mt-3 text-lg font-semibold text-white">Tested connectivity</h2>
            <p className="mt-3 text-sm leading-7 text-slate-300">
              This first step locks in reproducible frontend and backend health checks before any
              domain-specific complexity lands.
            </p>
          </article>
        </section>
      </section>
    </main>
  );
}
