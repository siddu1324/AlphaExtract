"use client";

import type { FormEvent } from "react";

import { startTransition, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";

import { authClient } from "@/src/features/auth/lib/auth-client";

export function LoginForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const nextDestination = searchParams.get("next") || "/dashboard";

  const [email, setEmail] = useState("analyst@alphaextract.ai");
  const [displayName, setDisplayName] = useState("Jordan Analyst");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setErrorMessage(null);

    try {
      await authClient.signIn({
        email,
        displayName,
      });

      startTransition(() => {
        router.replace(nextDestination);
        router.refresh();
      });
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Unable to sign in");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form
      className="space-y-5 rounded-3xl border border-white/10 bg-slate-950/80 p-8 shadow-panel"
      onSubmit={handleSubmit}
    >
      <div className="space-y-2">
        <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">
          Mock Firebase Session
        </p>
        <h1 className="text-3xl font-semibold text-white">Analyst sign in</h1>
        <p className="text-sm leading-7 text-slate-300">
          This local auth adapter sets an HTTP-only session cookie so protected routes work before
          the real Firebase provider is wired in.
        </p>
      </div>

      <div className="space-y-2">
        <label className="block text-sm font-medium text-slate-200" htmlFor="email">
          Work email
        </label>
        <input
          id="email"
          className="w-full rounded-2xl border border-white/10 bg-slate-900 px-4 py-3 text-sm text-white outline-none transition focus:border-electricCyan/60"
          name="email"
          type="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
        />
      </div>

      <div className="space-y-2">
        <label className="block text-sm font-medium text-slate-200" htmlFor="displayName">
          Display name
        </label>
        <input
          id="displayName"
          className="w-full rounded-2xl border border-white/10 bg-slate-900 px-4 py-3 text-sm text-white outline-none transition focus:border-electricCyan/60"
          name="displayName"
          type="text"
          value={displayName}
          onChange={(event) => setDisplayName(event.target.value)}
        />
      </div>

      {errorMessage ? (
        <div className="rounded-2xl border border-amber-400/20 bg-amber-400/10 px-4 py-3 text-sm text-amber-100">
          {errorMessage}
        </div>
      ) : null}

      <button
        className="w-full rounded-2xl bg-electricCyan px-4 py-3 text-sm font-semibold text-slateNight transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-70"
        disabled={isSubmitting}
        type="submit"
      >
        {isSubmitting ? "Signing in..." : "Continue to dashboard"}
      </button>
    </form>
  );
}
