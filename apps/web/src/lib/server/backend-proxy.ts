import { NextResponse } from "next/server";

import { ProxyRequestError, asProxyRequestError, readProxyError } from "@/src/lib/proxy-error";

export const DEFAULT_LOCAL_API_BASE_URL = "http://127.0.0.1:8000";

export function resolveApiBaseUrl(env: NodeJS.ProcessEnv = process.env): string {
  return (
    env.API_BASE_URL ??
    env.API_URL ??
    env.NEXT_PUBLIC_API_BASE_URL ??
    DEFAULT_LOCAL_API_BASE_URL
  );
}

export const API_BASE_URL = resolveApiBaseUrl();

type BackendRequestOptions = {
  init?: RequestInit;
  recoveryHint: string;
};

type ProxyFailureResponseOptions = {
  error: string;
  upstreamPath: string;
  recoveryHint: string;
  fallbackDetails?: string;
};

export async function fetchBackendResponse(
  upstreamPath: string,
  { init, recoveryHint }: BackendRequestOptions,
): Promise<Response> {
  try {
    return await fetch(`${API_BASE_URL}${upstreamPath}`, {
      cache: "no-store",
      ...init,
    });
  } catch {
    throw new ProxyRequestError({
      message: `FastAPI is not running on ${API_BASE_URL}`,
      status: 503,
      source: "fastapi",
      upstreamPath,
      upstreamStatus: null,
      recoveryHint,
    });
  }
}

export async function fetchBackendJson<T>(
  upstreamPath: string,
  { init, recoveryHint }: BackendRequestOptions,
): Promise<T> {
  const response = await fetchBackendResponse(upstreamPath, { init, recoveryHint });

  if (!response.ok) {
    throw await readProxyError(response, {
      fallbackMessage: `Backend request failed with status ${response.status}`,
      fallbackStatus: response.status,
      fallbackSource: "fastapi",
      fallbackUpstreamPath: upstreamPath,
      fallbackUpstreamStatus: response.status,
      fallbackRecoveryHint: recoveryHint,
    });
  }

  return (await response.json()) as T;
}

export function createProxyErrorResponse(
  error: unknown,
  { error: label, upstreamPath, recoveryHint, fallbackDetails }: ProxyFailureResponseOptions,
) {
  const proxyError = asProxyRequestError(error);

  if (proxyError) {
    return NextResponse.json(
      {
        error: label,
        details: proxyError.message,
        status: proxyError.status,
        source: proxyError.source,
        upstreamPath: proxyError.upstreamPath ?? upstreamPath,
        upstreamStatus: proxyError.upstreamStatus,
        recoveryHint: proxyError.recoveryHint ?? recoveryHint,
      },
      { status: proxyError.status },
    );
  }

  return NextResponse.json(
    {
      error: label,
      details: fallbackDetails ?? `FastAPI is not running on ${API_BASE_URL}`,
      status: 503,
      source: "fastapi",
      upstreamPath,
      upstreamStatus: null,
      recoveryHint,
    },
    { status: 503 },
  );
}
