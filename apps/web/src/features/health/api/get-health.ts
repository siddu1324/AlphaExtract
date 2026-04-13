import { readProxyError } from "@/src/lib/proxy-error";

export type HealthResponse = {
  status: "ok";
  service: string;
  version: string;
  environment: string;
};

export async function getHealth(): Promise<HealthResponse> {
  const response = await fetch("/api/health", {
    cache: "no-store",
  });

  if (!response.ok) {
    throw await readProxyError(response, {
      fallbackMessage: `health check failed with status ${response.status}`,
      fallbackUpstreamPath: "/api/v1/health",
      fallbackRecoveryHint:
        "Verify the FastAPI service is running and reachable from the Next.js web shell.",
    });
  }

  return (await response.json()) as HealthResponse;
}
