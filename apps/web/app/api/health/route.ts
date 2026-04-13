import type { HealthResponse } from "@/src/features/health/api/get-health";

import { NextResponse } from "next/server";

import {
  createProxyErrorResponse,
  fetchBackendJson,
} from "@/src/lib/server/backend-proxy";

const HEALTH_PATH = "/api/v1/health";
const HEALTH_RECOVERY_HINT =
  "Verify the FastAPI service is running and reachable from the Next.js web shell.";

export async function GET() {
  try {
    const payload = await fetchBackendJson<HealthResponse>(HEALTH_PATH, {
      recoveryHint: HEALTH_RECOVERY_HINT,
    });

    return NextResponse.json(payload, { status: 200 });
  } catch (error) {
    return createProxyErrorResponse(error, {
      error: "Backend health check failed",
      upstreamPath: HEALTH_PATH,
      recoveryHint: HEALTH_RECOVERY_HINT,
    });
  }
}
