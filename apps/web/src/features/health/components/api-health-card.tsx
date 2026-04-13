"use client";

import { useQuery } from "@tanstack/react-query";
import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";

import { getHealth } from "@/src/features/health/api/get-health";
import { RootState, setLastHealthCheck } from "@/src/store/store";

function DetailPill({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3">
      <p className="text-[11px] uppercase tracking-[0.24em] text-slate-500">{label}</p>
      <p className="mt-2 font-mono text-sm text-slate-100">{value}</p>
    </div>
  );
}

export function ApiHealthCard() {
  const dispatch = useDispatch();
  const lastHealthCheck = useSelector((state: RootState) => state.appShell.lastHealthCheck);

  const { data, error, isLoading, isSuccess } = useQuery({
    queryKey: ["platform-health", "api"],
    queryFn: getHealth,
  });

  useEffect(() => {
    if (isSuccess) {
      dispatch(setLastHealthCheck(new Date().toISOString()));
    }
  }, [dispatch, isSuccess]);

  if (isLoading) {
    return (
      <aside className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
        <p className="font-mono text-xs uppercase tracking-[0.28em] text-slate-500">Connectivity</p>
        <h2 className="mt-4 text-2xl font-semibold text-white">Checking API status</h2>
        <p className="mt-3 text-sm leading-7 text-slate-300">
          Waiting for the FastAPI health endpoint to respond.
        </p>
      </aside>
    );
  }

  if (error) {
    const message = error instanceof Error ? error.message : "unknown error";

    return (
      <aside className="rounded-3xl border border-amber-400/20 bg-slate-950/80 p-6">
        <p className="font-mono text-xs uppercase tracking-[0.28em] text-slate-500">Connectivity</p>
        <h2 className="mt-4 text-2xl font-semibold text-white">API Unavailable</h2>
        <p className="mt-3 text-sm leading-7 text-slate-300">
          The frontend could not reach the backend health endpoint.
        </p>
        <div className="mt-6 rounded-2xl border border-amber-400/20 bg-amber-400/10 px-4 py-3 font-mono text-sm text-amber-100">
          {message}
        </div>
      </aside>
    );
  }

  if (!data) {
    return null;
  }

  return (
    <aside className="rounded-3xl border border-electricCyan/20 bg-slate-950/80 p-6">
      <p className="font-mono text-xs uppercase tracking-[0.28em] text-slate-500">Connectivity</p>
      <div className="mt-4 flex items-center gap-3">
        <span className="inline-flex h-3 w-3 rounded-full bg-electricCyan shadow-[0_0_18px_rgba(86,214,255,0.75)]" />
        <h2 className="text-2xl font-semibold text-white">API Connected</h2>
      </div>
      <p className="mt-3 text-sm leading-7 text-slate-300">
        The web shell is receiving typed health payloads from the FastAPI service.
      </p>
      <div className="mt-6 grid gap-3 sm:grid-cols-2">
        <DetailPill label="Service" value={data.service} />
        <DetailPill label="Version" value={data.version} />
        <DetailPill label="Environment" value={data.environment} />
        <DetailPill label="Status" value={data.status} />
      </div>
      {lastHealthCheck ? (
        <p className="mt-6 text-xs uppercase tracking-[0.2em] text-slate-500">
          Last verified {new Date(lastHealthCheck).toLocaleTimeString()}
        </p>
      ) : null}
    </aside>
  );
}
