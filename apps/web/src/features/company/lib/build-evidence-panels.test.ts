import type { ClaimGraphSnapshot } from "@alphaextract/shared-types";

import { buildEvidencePanels } from "@/src/features/company/lib/build-evidence-panels";

const graph: ClaimGraphSnapshot = {
  company_id: "company_nvda",
  store_name: "in-memory-claim-graph-store",
  synced_at: "2026-04-11T22:30:00Z",
  nodes: [
    {
      node_id: "topic:company_nvda:ai-demand",
      node_type: "topic",
      label: "AI demand",
      attributes: {},
    },
    {
      node_id: "claim:claim_001",
      node_type: "claim",
      label: "AI demand reaccelerated across hyperscalers.",
      attributes: {},
    },
    {
      node_id: "evidence:evidence_001",
      node_type: "evidence",
      label: "Demand continues to outstrip our ability to ship capacity.",
      attributes: {
        speaker: "Chief Executive Officer",
      },
    },
  ],
  edges: [
    {
      edge_id: "edge_claim_topic",
      edge_type: "claim_about_topic",
      source_node_id: "claim:claim_001",
      target_node_id: "topic:company_nvda:ai-demand",
      attributes: {},
    },
    {
      edge_id: "edge_claim_evidence",
      edge_type: "claim_supported_by_evidence",
      source_node_id: "claim:claim_001",
      target_node_id: "evidence:evidence_001",
      attributes: {},
    },
  ],
  node_count: 3,
  edge_count: 2,
};

describe("buildEvidencePanels", () => {
  it("groups graph claims and evidence under topic panels", () => {
    const panels = buildEvidencePanels(graph);

    expect(panels).toHaveLength(1);
    expect(panels[0]).toEqual({
      topic: "AI demand",
      claimCount: 1,
      evidenceCount: 1,
      claims: [
        {
          claimId: "claim:claim_001",
          statement: "AI demand reaccelerated across hyperscalers.",
          evidence: [
            {
              evidenceId: "evidence:evidence_001",
              quote: "Demand continues to outstrip our ability to ship capacity.",
              speaker: "Chief Executive Officer",
            },
          ],
        },
      ],
    });
  });
});
