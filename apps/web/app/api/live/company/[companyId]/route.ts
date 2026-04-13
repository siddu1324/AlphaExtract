import type { CompanyLiveConsoleResponse } from "@alphaextract/shared-types";

import { NextResponse } from "next/server";

import {
  createProxyErrorResponse,
  fetchBackendJson,
} from "@/src/lib/server/backend-proxy";

const LIVE_RECOVERY_HINT =
  "Verify the FastAPI live console endpoint is reachable and the seeded session payload exists.";

export async function GET(
  _request: Request,
  context: { params: Promise<{ companyId: string }> },
) {
  const { companyId } = await context.params;
  const livePath = `/api/v1/live/${companyId}`;

  try {
    const payload = await fetchBackendJson<CompanyLiveConsoleResponse>(livePath, {
      recoveryHint: LIVE_RECOVERY_HINT,
    });

    return NextResponse.json(payload, { status: 200 });
  } catch (error) {
    return createProxyErrorResponse(error, {
      error: "Backend live console request failed",
      upstreamPath: livePath,
      recoveryHint: LIVE_RECOVERY_HINT,
    });
  }
}
