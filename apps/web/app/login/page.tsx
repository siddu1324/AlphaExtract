import { Suspense } from "react";

import { LoginForm } from "@/src/features/auth/components/login-form";

export default function LoginPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-7xl items-center px-6 py-12 lg:px-10">
      <div className="grid w-full gap-8 lg:grid-cols-[1.2fr_0.9fr]">
        <section className="space-y-6 rounded-3xl border border-white/10 bg-white/5 p-8 shadow-panel">
          <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
            AlphaExtract Live
          </p>
          <h1 className="max-w-3xl text-5xl font-semibold leading-tight text-white">
            Research workflow auth shell for the live narrative intelligence console.
          </h1>
          <p className="max-w-2xl text-base leading-8 text-slate-300">
            This step ships the protected analyst shell with a local mock adapter that mirrors the
            shape of a future Firebase session flow. The session is cookie-backed so route
            protection works in both server and middleware paths.
          </p>
          <div className="grid gap-4 md:grid-cols-3">
            <div className="rounded-2xl border border-white/10 bg-slate-950/75 p-4 text-sm text-slate-300">
              Protected dashboard route
            </div>
            <div className="rounded-2xl border border-white/10 bg-slate-950/75 p-4 text-sm text-slate-300">
              Mock Firebase-compatible session
            </div>
            <div className="rounded-2xl border border-white/10 bg-slate-950/75 p-4 text-sm text-slate-300">
              Seeded watchlist operator view
            </div>
          </div>
        </section>

        <Suspense
          fallback={
            <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-8 shadow-panel">
              <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
                Mock Firebase Session
              </p>
              <h1 className="mt-4 text-3xl font-semibold text-white">Loading sign-in shell</h1>
              <p className="mt-3 text-sm leading-7 text-slate-300">
                Preparing the protected analyst login surface.
              </p>
            </div>
          }
        >
          <LoginForm />
        </Suspense>
      </div>
    </main>
  );
}
