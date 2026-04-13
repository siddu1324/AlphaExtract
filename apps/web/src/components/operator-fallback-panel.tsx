import Link from "next/link";

import { asProxyRequestError } from "@/src/lib/proxy-error";

type FallbackAction = {
  href: string;
  label: string;
};

function DetailPill({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3">
      <p className="text-[11px] uppercase tracking-[0.24em] text-slate-500">{label}</p>
      <p className="mt-2 font-mono text-sm text-slate-100">{value}</p>
    </div>
  );
}

export function OperatorFallbackPanel({
  eyebrow,
  title,
  description,
  error,
  actions = [],
}: {
  eyebrow: string;
  title: string;
  description: string;
  error?: unknown;
  actions?: FallbackAction[];
}) {
  const proxyError = asProxyRequestError(error);

  return (
    <section className="rounded-3xl border border-amber-400/20 bg-slate-950/75 p-8">
      <p className="font-mono text-xs uppercase tracking-[0.24em] text-slate-500">{eyebrow}</p>
      <h1 className="mt-4 text-3xl font-semibold text-white">{title}</h1>
      <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-300">{description}</p>

      {proxyError ? (
        <>
          <div className="mt-6 rounded-2xl border border-amber-400/20 bg-amber-400/10 px-4 py-3 text-sm text-amber-100">
            {proxyError.message}
          </div>
          <div className="mt-6 grid gap-3 md:grid-cols-3">
            <DetailPill label="Status" value={String(proxyError.status)} />
            <DetailPill label="Source" value={proxyError.source} />
            <DetailPill
              label="Upstream"
              value={proxyError.upstreamPath ?? "Not provided"}
            />
          </div>
          {proxyError.recoveryHint ? (
            <p className="mt-4 text-sm leading-7 text-slate-300">{proxyError.recoveryHint}</p>
          ) : null}
        </>
      ) : null}

      {actions.length > 0 ? (
        <div className="mt-6 flex flex-wrap gap-3">
          {actions.map((action) => (
            <Link
              key={action.href}
              className="inline-flex rounded-2xl border border-white/10 px-4 py-3 text-sm font-medium text-white transition hover:border-electricCyan/50 hover:text-electricCyan"
              href={action.href}
            >
              {action.label}
            </Link>
          ))}
        </div>
      ) : null}
    </section>
  );
}
