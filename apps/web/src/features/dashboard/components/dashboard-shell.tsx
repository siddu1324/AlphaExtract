"use client";

import type { AuthSession } from "@alphaextract/shared-types";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useDispatch, useSelector } from "react-redux";

import { OperatorFallbackPanel } from "@/src/components/operator-fallback-panel";
import { authClient } from "@/src/features/auth/lib/auth-client";
import { togglePinned } from "@/src/features/watchlist/store/watchlist-slice";
import type { RootState } from "@/src/store/store";

const driftTone = {
  stable: "text-emerald-300",
  emerging: "text-amber-300",
  shifting: "text-electricCyan",
} as const;

export function DashboardShell({ session }: { session: AuthSession }) {
  const router = useRouter();
  const dispatch = useDispatch();
  const watchlist = useSelector((state: RootState) => state.watchlist.items);
  const [isSigningOut, setIsSigningOut] = useState(false);

  async function handleSignOut() {
    setIsSigningOut(true);
    await authClient.signOut();
    router.replace("/login");
    router.refresh();
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-7xl flex-col gap-8 px-6 py-10 lg:px-10">
      <header className="grid gap-6 rounded-3xl border border-white/10 bg-white/5 p-8 shadow-panel lg:grid-cols-[1.5fr_1fr]">
        <div className="space-y-4">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            Watchlist Command Center
          </p>
          <h1 className="text-4xl font-semibold text-white">AlphaExtract Live dashboard</h1>
          <p className="max-w-3xl text-sm leading-7 text-slate-300">
            Daily monitoring mode is active. Narrative drift, contradiction pressure, and upcoming
            earnings posture are organized into a single operator surface.
          </p>
        </div>

        <aside className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">Session</p>
          <div className="mt-4 space-y-2">
            <h2 className="text-2xl font-semibold text-white">{session.user.displayName}</h2>
            <p className="text-sm text-slate-300">{session.user.email}</p>
            <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
              Provider {session.provider}
            </p>
          </div>
          <button
            className="mt-6 rounded-2xl border border-white/10 px-4 py-3 text-sm font-medium text-white transition hover:border-electricCyan/50 hover:text-electricCyan"
            disabled={isSigningOut}
            onClick={handleSignOut}
            type="button"
          >
            {isSigningOut ? "Signing out..." : "Sign out"}
          </button>
        </aside>
      </header>

      {watchlist.length === 0 ? (
        <OperatorFallbackPanel
          eyebrow="Watchlist"
          title="Watchlist empty"
          description="No companies are being tracked yet. Seed or connect a watchlist to start daily monitoring."
          actions={[{ href: "/login", label: "Return to login" }]}
        />
      ) : (
        <section className="grid gap-4 lg:grid-cols-3">
          {watchlist.map((item) => (
            <article
              key={item.companyId}
              className="rounded-3xl border border-white/10 bg-slate-950/75 p-6"
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
                    {item.monitoringMode.replace("_", " ")}
                  </p>
                  <h2 className="mt-3 text-2xl font-semibold text-white">{item.ticker}</h2>
                  <p className="mt-1 text-sm text-slate-300">{item.name}</p>
                </div>
                <button
                  className="rounded-full border border-white/10 px-3 py-1 text-xs uppercase tracking-[0.16em] text-slate-300 transition hover:border-electricCyan/40 hover:text-electricCyan"
                  onClick={() => dispatch(togglePinned(item.companyId))}
                  type="button"
                >
                  {item.isPinned ? "Pinned" : "Pin"}
                </button>
              </div>

              <div className="mt-6 flex items-center gap-3 text-xs uppercase tracking-[0.18em] text-slate-500">
                <span className={driftTone[item.driftBand]}>{item.driftBand}</span>
                <span>{item.alertCount} alerts</span>
              </div>

              <p className="mt-4 text-sm leading-7 text-slate-300">{item.latestNarrative}</p>
              <div className="mt-6 flex items-center justify-between gap-4">
                <p className="font-mono text-xs uppercase tracking-[0.16em] text-slate-500">
                  Last signal {new Date(item.lastSignalAt).toLocaleString()}
                </p>
                <Link
                  className="rounded-full border border-white/10 px-3 py-2 text-xs uppercase tracking-[0.16em] text-slate-300 transition hover:border-electricCyan/40 hover:text-electricCyan"
                  href={`/dashboard/company/${item.companyId}`}
                >
                  Open dossier
                </Link>
              </div>
            </article>
          ))}
        </section>
      )}
    </main>
  );
}
