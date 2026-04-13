import type { CompanyIntelligenceResponse } from "@alphaextract/shared-types";

import { readProxyError } from "@/src/lib/proxy-error";

export async function getCompanyIntelligence(
  companyId: string,
): Promise<CompanyIntelligenceResponse> {
  const response = await fetch(`/api/intelligence/company/${companyId}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw await readProxyError(response, {
      fallbackMessage: `Company intelligence request failed with status ${response.status}`,
      fallbackUpstreamPath: `/api/v1/graph/${companyId}`,
      fallbackRecoveryHint:
        "Verify the FastAPI API is running and that the graph sync endpoint can materialize the dossier snapshot.",
    });
  }

  return (await response.json()) as CompanyIntelligenceResponse;
}
