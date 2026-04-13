import type {
  ClaimGraphNode,
  ClaimGraphSnapshot,
  GraphAttributeValue,
} from "@alphaextract/shared-types";

export type EvidencePanel = {
  topic: string;
  claimCount: number;
  evidenceCount: number;
  claims: {
    claimId: string;
    statement: string;
    evidence: {
      evidenceId: string;
      quote: string;
      speaker?: string;
    }[];
  }[];
};

function readStringAttribute(value: GraphAttributeValue | undefined): string | undefined {
  return typeof value === "string" ? value : undefined;
}

function toEvidenceRecord(node: ClaimGraphNode | undefined) {
  if (!node || node.node_type !== "evidence") {
    return null;
  }

  return {
    evidenceId: node.node_id,
    quote: node.label,
    speaker: readStringAttribute(node.attributes.speaker),
  };
}

export function buildEvidencePanels(graph: ClaimGraphSnapshot): EvidencePanel[] {
  const nodeById = new Map(graph.nodes.map((node) => [node.node_id, node]));
  const evidenceNodeIdsByClaimId = new Map<string, string[]>();

  for (const edge of graph.edges) {
    if (edge.edge_type !== "claim_supported_by_evidence") {
      continue;
    }

    const evidenceIds = evidenceNodeIdsByClaimId.get(edge.source_node_id) ?? [];
    evidenceIds.push(edge.target_node_id);
    evidenceNodeIdsByClaimId.set(edge.source_node_id, evidenceIds);
  }

  const panelsByTopic = new Map<string, EvidencePanel>();

  for (const edge of graph.edges) {
    if (edge.edge_type !== "claim_about_topic") {
      continue;
    }

    const claimNode = nodeById.get(edge.source_node_id);
    const topicNode = nodeById.get(edge.target_node_id);

    if (!claimNode || claimNode.node_type !== "claim" || !topicNode || topicNode.node_type !== "topic") {
      continue;
    }

    const evidence = (evidenceNodeIdsByClaimId.get(claimNode.node_id) ?? [])
      .map((evidenceNodeId) => toEvidenceRecord(nodeById.get(evidenceNodeId)))
      .filter((record): record is NonNullable<typeof record> => record !== null);

    const panel =
      panelsByTopic.get(topicNode.label) ??
      ({
        topic: topicNode.label,
        claimCount: 0,
        evidenceCount: 0,
        claims: [],
      } satisfies EvidencePanel);

    panel.claims.push({
      claimId: claimNode.node_id,
      statement: claimNode.label,
      evidence,
    });
    panel.claimCount += 1;
    panel.evidenceCount += evidence.length;

    panelsByTopic.set(topicNode.label, panel);
  }

  return [...panelsByTopic.values()].sort(
    (left, right) => right.evidenceCount - left.evidenceCount || left.topic.localeCompare(right.topic),
  );
}
