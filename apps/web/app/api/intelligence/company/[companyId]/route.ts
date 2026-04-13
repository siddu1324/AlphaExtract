import type {
  ClaimGraphResponse,
  Company,
  CompanyIntelligenceResponse,
  ContradictionsResponse,
  TopicStatesResponse,
} from "@alphaextract/shared-types";

import { NextResponse } from "next/server";

import { asProxyRequestError } from "@/src/lib/proxy-error";
import {
  createProxyErrorResponse,
  fetchBackendJson,
} from "@/src/lib/server/backend-proxy";

const COMPANY_PATH = (companyId: string) => `/api/v1/companies/${companyId}`;
const DRIFT_PATH = (companyId: string) => `/api/v1/drift/${companyId}`;
const CONTRADICTIONS_PATH = (companyId: string) => `/api/v1/contradictions/${companyId}`;
const GRAPH_PATH = (companyId: string) => `/api/v1/graph/${companyId}`;
const GRAPH_SYNC_PATH = (companyId: string) => `/api/v1/graph/${companyId}/sync`;
const INTELLIGENCE_RECOVERY_HINT =
  "Verify the FastAPI API is running and that the graph sync endpoint can materialize the dossier snapshot.";

async function fetchCompanyGraph(companyId: string): Promise<ClaimGraphResponse> {
  try {
    return await fetchBackendJson<ClaimGraphResponse>(GRAPH_PATH(companyId), {
      recoveryHint: INTELLIGENCE_RECOVERY_HINT,
    });
  } catch (error) {
    if (asProxyRequestError(error)?.status !== 404) {
      throw error;
    }
  }

  return fetchBackendJson<ClaimGraphResponse>(GRAPH_SYNC_PATH(companyId), {
    init: { method: "POST" },
    recoveryHint: INTELLIGENCE_RECOVERY_HINT,
  });
}

export async function GET(
  _request: Request,
  context: { params: Promise<{ companyId: string }> },
) {
  const { companyId } = await context.params;

  try {
    const [company, driftPayload, contradictionsPayload, graphPayload] = await Promise.all([
      fetchBackendJson<Company>(COMPANY_PATH(companyId), {
        recoveryHint: INTELLIGENCE_RECOVERY_HINT,
      }),
      fetchBackendJson<TopicStatesResponse>(DRIFT_PATH(companyId), {
        recoveryHint: INTELLIGENCE_RECOVERY_HINT,
      }),
      fetchBackendJson<ContradictionsResponse>(CONTRADICTIONS_PATH(companyId), {
        recoveryHint: INTELLIGENCE_RECOVERY_HINT,
      }),
      fetchCompanyGraph(companyId),
    ]);

    const payload: CompanyIntelligenceResponse = {
      company,
      topic_states: driftPayload.topic_states,
      contradictions: contradictionsPayload.contradictions,
      graph: graphPayload.graph,
    };

    return NextResponse.json(payload, { status: 200 });
  } catch (error) {
    return createProxyErrorResponse(error, {
      error: "Backend company intelligence failed",
      upstreamPath: GRAPH_PATH(companyId),
      recoveryHint: INTELLIGENCE_RECOVERY_HINT,
    });
  }
}
