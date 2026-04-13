export type ProxyErrorEnvelope = {
  error?: string;
  details?: string;
  detail?: string;
  status?: number;
  source?: string;
  upstreamPath?: string;
  upstreamStatus?: number | null;
  recoveryHint?: string;
};

type ProxyRequestErrorInit = {
  message: string;
  status?: number;
  source?: string;
  upstreamPath?: string;
  upstreamStatus?: number | null;
  recoveryHint?: string;
};

type ReadProxyErrorOptions = {
  fallbackMessage: string;
  fallbackStatus?: number;
  fallbackSource?: string;
  fallbackUpstreamPath?: string;
  fallbackUpstreamStatus?: number | null;
  fallbackRecoveryHint?: string;
};

export class ProxyRequestError extends Error {
  readonly status: number;
  readonly source: string;
  readonly upstreamPath?: string;
  readonly upstreamStatus: number | null;
  readonly recoveryHint?: string;

  constructor({
    message,
    status = 503,
    source = "fastapi",
    upstreamPath,
    upstreamStatus = null,
    recoveryHint,
  }: ProxyRequestErrorInit) {
    super(message);
    this.name = "ProxyRequestError";
    this.status = status;
    this.source = source;
    this.upstreamPath = upstreamPath;
    this.upstreamStatus = upstreamStatus;
    this.recoveryHint = recoveryHint;
  }
}

export function asProxyRequestError(error: unknown): ProxyRequestError | null {
  return error instanceof ProxyRequestError ? error : null;
}

export async function readProxyError(
  response: Response,
  {
    fallbackMessage,
    fallbackStatus = response.status,
    fallbackSource = "fastapi",
    fallbackUpstreamPath,
    fallbackUpstreamStatus = response.status,
    fallbackRecoveryHint,
  }: ReadProxyErrorOptions,
): Promise<ProxyRequestError> {
  const payload = (await response.json().catch(() => null)) as ProxyErrorEnvelope | null;

  return new ProxyRequestError({
    message: payload?.details ?? payload?.detail ?? payload?.error ?? fallbackMessage,
    status: payload?.status ?? fallbackStatus,
    source: payload?.source ?? fallbackSource,
    upstreamPath: payload?.upstreamPath ?? fallbackUpstreamPath,
    upstreamStatus: payload?.upstreamStatus ?? fallbackUpstreamStatus,
    recoveryHint: payload?.recoveryHint ?? fallbackRecoveryHint,
  });
}
