"use client";

import type { LiveConsoleEvent, LiveEventType } from "@alphaextract/shared-types";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { useSelector } from "react-redux";

import { OperatorFallbackPanel } from "@/src/components/operator-fallback-panel";
import { getCompanyLiveConsole } from "@/src/features/live/api/get-company-live-console";
import type { RootState } from "@/src/store/store";

const eventTone: Record<LiveEventType, string> = {
  transcript_chunk: "text-slate-300",
  claim: "text-electricCyan",
  contradiction: "text-amber-300",
  qa_hotspot: "text-rose-300",
  tone_signal: "text-violet-300",
};

function humanizeToken(value: string): string {
  return value.replaceAll("_", " ");
}

function formatOffset(timeMs: number): string {
  const minutes = Math.floor(timeMs / 60_000);
  const seconds = Math.floor((timeMs % 60_000) / 1_000);

  return `${minutes}:${seconds.toString().padStart(2, "0")}`;
}

function getLatestVisibleEvent(events: LiveConsoleEvent[]): LiveConsoleEvent | undefined {
  return events[events.length - 1];
}

export function CompanyLiveConsolePage({ companyId }: { companyId: string }) {
  const watchlistEntry = useSelector((state: RootState) =>
    state.watchlist.items.find((item) => item.companyId === companyId),
  );
  const liveQuery = useQuery({
    queryKey: ["company-live-console", companyId],
    queryFn: () => getCompanyLiveConsole(companyId),
    retry: false,
  });
  const liveData = liveQuery.data;
  const [visibleEventCount, setVisibleEventCount] = useState(0);

  useEffect(() => {
    if (!liveData) {
      return;
    }

    setVisibleEventCount(Math.min(1, liveData.events.length));
  }, [liveData]);

  useEffect(() => {
    if (!liveData || liveData.events.length <= 1) {
      return;
    }

    const intervalId = window.setInterval(() => {
      setVisibleEventCount((current) => {
        if (current >= liveData.events.length) {
          window.clearInterval(intervalId);
          return current;
        }

        const nextCount = current + 1;
        if (nextCount >= liveData.events.length) {
          window.clearInterval(intervalId);
        }

        return nextCount;
      });
    }, 1_200);

    return () => window.clearInterval(intervalId);
  }, [liveData]);

  if (liveQuery.isLoading) {
    return (
      <main className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-10 lg:px-10">
        <section className="rounded-3xl border border-white/10 bg-slate-950/75 p-8">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Live mode
          </p>
          <h1 className="mt-4 text-3xl font-semibold text-white">Connecting live console</h1>
          <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-300">
            Preparing the simulated earnings stream, live claim extraction feed, and operator side
            panels.
          </p>
        </section>
      </main>
    );
  }

  if (liveQuery.isError || !liveData) {
    return (
      <main className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-10 lg:px-10">
        <OperatorFallbackPanel
          eyebrow="Live mode"
          title="Live console unavailable"
          description="The operator surface could not load the seeded or live transcript stream."
          error={liveQuery.error}
          actions={[
            { href: `/dashboard/company/${companyId}`, label: "Back to dossier" },
            {
              href: `/dashboard/company/${companyId}/report?type=post_earnings`,
              label: "Open report",
            },
          ]}
        />
      </main>
    );
  }

  const { claims, company, contradictions, events, qa_hotspots: qaHotspots, session, tone_events: toneEvents } =
    liveData;
  const visibleEvents = events.slice(0, visibleEventCount);
  const latestEvent = getLatestVisibleEvent(visibleEvents);
  const surfacedIds = new Set(visibleEvents.flatMap((event) => event.related_ids));
  const surfacedContradictions = contradictions.filter((contradiction) =>
    surfacedIds.has(contradiction.contradiction_id),
  );
  const surfacedToneEvents = toneEvents.filter((toneEvent) => surfacedIds.has(toneEvent.tone_event_id));
  const surfacedQaHotspots = qaHotspots.filter((hotspot) => surfacedIds.has(hotspot.hotspot_id));

  return (
    <main className="mx-auto flex min-h-screen max-w-7xl flex-col gap-8 px-6 py-10 lg:px-10">
      <header className="grid gap-6 rounded-3xl border border-white/10 bg-white/5 p-8 shadow-panel lg:grid-cols-[1.35fr_1fr]">
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-3 font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            <span>Live earnings console</span>
            <span>{company.ticker}</span>
            <span>{session.quarter}</span>
          </div>
          <h1 className="text-4xl font-semibold text-white">Live earnings console</h1>
          <p className="max-w-3xl text-sm leading-7 text-slate-300">
            This seeded console simulates transcript arrival, claim extraction, contradiction
            escalation, Q&amp;A hotspot detection, and tone cue surfacing against the current quarter.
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
              href={`/dashboard/company/${companyId}`}
            >
              Back to dossier
            </Link>
          </div>
        </div>

        <aside className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Stream status</p>
          <div className="mt-4 space-y-3 text-sm text-slate-300">
            <p>Session {humanizeToken(session.status)}</p>
            <p>Source {session.source_title}</p>
            <p>Started {new Date(session.started_at).toLocaleString()}</p>
            <p>
              Progress {visibleEvents.length} / {session.event_count}
            </p>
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

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Visible events
          </p>
          <p className="mt-4 text-4xl font-semibold text-white">{visibleEvents.length}</p>
        </article>
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Claims</p>
          <p className="mt-4 text-4xl font-semibold text-white">{claims.length}</p>
        </article>
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Tone cues
          </p>
          <p className="mt-4 text-4xl font-semibold text-white">{toneEvents.length}</p>
        </article>
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Q&amp;A hotspots
          </p>
          <p className="mt-4 text-4xl font-semibold text-white">{qaHotspots.length}</p>
        </article>
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.25fr_0.75fr]">
        <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
          <div className="flex items-center justify-between gap-3">
            <div>
              <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
                Event feed
              </p>
              <h2 className="mt-3 text-2xl font-semibold text-white">Simulated transcript stream</h2>
            </div>
            <p className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
              {session.source_item_id}
            </p>
          </div>

          <div className="mt-6 space-y-4">
            {visibleEvents.map((event) => (
              <article
                key={event.event_id}
                className="rounded-2xl border border-white/10 bg-white/5 p-5"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <span
                      className={`font-mono text-xs uppercase tracking-[0.18em] ${eventTone[event.event_type]}`}
                    >
                      {humanizeToken(event.event_type)}
                    </span>
                    <span className="font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
                      {formatOffset(event.event_time_ms)}
                    </span>
                  </div>
                  {event.speaker ? (
                    <span className="font-mono text-xs uppercase tracking-[0.16em] text-slate-500">
                      {event.speaker}
                    </span>
                  ) : null}
                </div>
                <h3 className="mt-3 text-lg font-medium text-white">{event.title}</h3>
                <p className="mt-3 text-sm leading-7 text-slate-300">{event.detail}</p>
              </article>
            ))}
          </div>
        </article>

        <div className="space-y-6">
          <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
            <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
              Latest cue
            </p>
            {latestEvent ? (
              <>
                <h2 className="mt-3 text-2xl font-semibold text-white">{latestEvent.title}</h2>
                <p className="mt-3 font-mono text-xs uppercase tracking-[0.18em] text-slate-500">
                  {humanizeToken(latestEvent.event_type)} at {formatOffset(latestEvent.event_time_ms)}
                </p>
                {latestEvent.speaker ? (
                  <p className="mt-2 text-sm leading-7 text-slate-300">{latestEvent.speaker}</p>
                ) : null}
              </>
            ) : (
              <p className="mt-3 text-sm leading-7 text-slate-300">
                Waiting for the first simulated event to arrive.
              </p>
            )}
          </article>

          <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
            <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
              Contradiction watch
            </p>
            <div className="mt-4 space-y-4">
              {surfacedContradictions.length === 0 ? (
                <p className="rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-300">
                  No contradiction cues have surfaced in the stream yet.
                </p>
              ) : (
                surfacedContradictions.map((contradiction) => (
                  <div
                    key={contradiction.contradiction_id}
                    className="rounded-2xl border border-white/10 bg-white/5 p-4"
                  >
                    <h3 className="text-sm font-medium text-white">{contradiction.topic}</h3>
                    <p className="mt-2 text-sm leading-7 text-slate-300">{contradiction.rationale}</p>
                  </div>
                ))
              )}
            </div>
          </article>

          <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
            <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
              Tone cues
            </p>
            <div className="mt-4 space-y-4">
              {surfacedToneEvents.length === 0 ? (
                <p className="rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-300">
                  No tone cues have surfaced in the stream yet.
                </p>
              ) : (
                surfacedToneEvents.map((toneEvent) => (
                  <div
                    key={toneEvent.tone_event_id}
                    className="rounded-2xl border border-white/10 bg-white/5 p-4"
                  >
                    <h3 className="text-sm font-medium text-white">
                      {humanizeToken(toneEvent.signal_type)}
                    </h3>
                    <p className="mt-2 text-sm leading-7 text-slate-300">{toneEvent.note}</p>
                  </div>
                ))
              )}
            </div>
          </article>

          <article className="rounded-3xl border border-white/10 bg-slate-950/75 p-6">
            <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
              Q&amp;A hotspots
            </p>
            <div className="mt-4 space-y-4">
              {surfacedQaHotspots.length === 0 ? (
                <p className="rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-300">
                  No Q&amp;A hotspots have surfaced in the stream yet.
                </p>
              ) : (
                surfacedQaHotspots.map((hotspot) => (
                  <div
                    key={hotspot.hotspot_id}
                    className="rounded-2xl border border-white/10 bg-white/5 p-4"
                  >
                    <h3 className="text-sm font-medium text-white">{hotspot.topic}</h3>
                    <p className="mt-2 text-sm leading-7 text-slate-300">{hotspot.excerpt}</p>
                  </div>
                ))
              )}
            </div>
          </article>
        </div>
      </section>
    </main>
  );
}
