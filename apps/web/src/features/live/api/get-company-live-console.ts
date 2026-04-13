import type { CompanyLiveConsoleResponse } from "@alphaextract/shared-types";

import { readProxyError } from "@/src/lib/proxy-error";

export async function getCompanyLiveConsole(
  companyId: string,
): Promise<CompanyLiveConsoleResponse> {
  const response = await fetch(`/api/live/company/${companyId}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw await readProxyError(response, {
      fallbackMessage: `Live console request failed with status ${response.status}`,
      fallbackUpstreamPath: `/api/v1/live/${companyId}`,
      fallbackRecoveryHint:
        "Verify the FastAPI live console endpoint is reachable and the seeded session payload exists.",
    });
  }

  return (await response.json()) as CompanyLiveConsoleResponse;
}
