import re
from datetime import UTC, datetime

from app.adapters.graph.base import ClaimGraphStore
from app.domain.models import Claim, Company, SourceItem
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
from app.schemas.graph import (
    ClaimGraphEdge,
    ClaimGraphNode,
    ClaimGraphSnapshot,
    GraphEdgeType,
    GraphNodeType,
)
from app.services.errors import ResourceNotFoundError


def _slugify(value: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return normalized or "item"


class GraphService:
    def __init__(
        self,
        company_repository: InMemoryCompanyRepository,
        source_item_repository: InMemorySourceItemRepository,
        claim_repository: InMemoryClaimRepository,
        graph_store: ClaimGraphStore,
    ):
        self._company_repository = company_repository
        self._source_item_repository = source_item_repository
        self._claim_repository = claim_repository
        self._graph_store = graph_store

    def get_company_graph(self, company_id: str) -> ClaimGraphSnapshot:
        self._require_company(company_id)
        graph = self._graph_store.get(company_id)
        if graph is None:
            msg = f"Claim graph for '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return graph

    def sync_company_graph(self, company_id: str) -> ClaimGraphSnapshot:
        company = self._require_company(company_id)
        source_items = sorted(
            self._source_item_repository.list_by_company(company_id),
            key=lambda source_item: source_item.source_item_id,
        )
        claims = sorted(
            self._claim_repository.list_by_company(company_id),
            key=lambda claim: claim.claim_id,
        )

        graph = self._build_graph(company, source_items, claims)
        return self._graph_store.put(graph)

    def _require_company(self, company_id: str) -> Company:
        company = self._company_repository.get(company_id)
        if company is None:
            msg = f"Company '{company_id}' was not found."
            raise ResourceNotFoundError(msg)
        return company

    def _build_graph(
        self,
        company: Company,
        source_items: list[SourceItem],
        claims: list[Claim],
    ) -> ClaimGraphSnapshot:
        nodes: dict[str, ClaimGraphNode] = {}
        edges: dict[str, ClaimGraphEdge] = {}
        source_item_by_id = {
            source_item.source_item_id: source_item for source_item in source_items
        }

        company_node_id = f"company:{company.company_id}"
        nodes[company_node_id] = ClaimGraphNode(
            node_id=company_node_id,
            node_type=GraphNodeType.COMPANY,
            label=company.name,
            attributes={
                "ticker": company.ticker,
                "sector": company.sector,
                "primary_exchange": company.primary_exchange,
            },
        )

        for source_item in source_items:
            source_node_id = f"source_item:{source_item.source_item_id}"
            nodes[source_node_id] = ClaimGraphNode(
                node_id=source_node_id,
                node_type=GraphNodeType.SOURCE_ITEM,
                label=source_item.title,
                attributes={
                    "source_type": source_item.source_type.value,
                    "quarter": source_item.quarter,
                    "source_label": source_item.source_label,
                    "narrative_side": source_item.narrative_side.value,
                },
            )
            edge_id = (
                f"edge:{company_node_id}:"
                f"{GraphEdgeType.COMPANY_HAS_SOURCE_ITEM.value}:"
                f"{source_node_id}"
            )
            edges[edge_id] = ClaimGraphEdge(
                edge_id=edge_id,
                edge_type=GraphEdgeType.COMPANY_HAS_SOURCE_ITEM,
                source_node_id=company_node_id,
                target_node_id=source_node_id,
            )

        for claim in claims:
            claim_node_id = f"claim:{claim.claim_id}"
            nodes[claim_node_id] = ClaimGraphNode(
                node_id=claim_node_id,
                node_type=GraphNodeType.CLAIM,
                label=claim.statement,
                attributes={
                    "quarter": claim.quarter,
                    "topic": claim.topic,
                    "polarity": claim.polarity.value,
                    "confidence_language": claim.confidence_language.value,
                },
            )

            company_claim_edge_id = (
                f"edge:{company_node_id}:{GraphEdgeType.COMPANY_HAS_CLAIM.value}:{claim_node_id}"
            )
            edges[company_claim_edge_id] = ClaimGraphEdge(
                edge_id=company_claim_edge_id,
                edge_type=GraphEdgeType.COMPANY_HAS_CLAIM,
                source_node_id=company_node_id,
                target_node_id=claim_node_id,
            )

            topic_node_id = f"topic:{company.company_id}:{_slugify(claim.topic)}"
            nodes.setdefault(
                topic_node_id,
                ClaimGraphNode(
                    node_id=topic_node_id,
                    node_type=GraphNodeType.TOPIC,
                    label=claim.topic,
                ),
            )
            claim_topic_edge_id = (
                f"edge:{claim_node_id}:{GraphEdgeType.CLAIM_ABOUT_TOPIC.value}:{topic_node_id}"
            )
            edges[claim_topic_edge_id] = ClaimGraphEdge(
                edge_id=claim_topic_edge_id,
                edge_type=GraphEdgeType.CLAIM_ABOUT_TOPIC,
                source_node_id=claim_node_id,
                target_node_id=topic_node_id,
            )

            source_item = source_item_by_id.get(claim.source_item_id)
            source_node_id = f"source_item:{claim.source_item_id}"
            if source_item is None and source_node_id not in nodes:
                nodes[source_node_id] = ClaimGraphNode(
                    node_id=source_node_id,
                    node_type=GraphNodeType.SOURCE_ITEM,
                    label=claim.source_item_id,
                    attributes={"missing": True},
                )
            claim_source_edge_id = (
                f"edge:{claim_node_id}:"
                f"{GraphEdgeType.CLAIM_SUPPORTED_BY_SOURCE_ITEM.value}:"
                f"{source_node_id}"
            )
            edges[claim_source_edge_id] = ClaimGraphEdge(
                edge_id=claim_source_edge_id,
                edge_type=GraphEdgeType.CLAIM_SUPPORTED_BY_SOURCE_ITEM,
                source_node_id=claim_node_id,
                target_node_id=source_node_id,
            )

            for evidence in claim.evidence:
                evidence_node_id = f"evidence:{evidence.evidence_id}"
                nodes.setdefault(
                    evidence_node_id,
                    ClaimGraphNode(
                        node_id=evidence_node_id,
                        node_type=GraphNodeType.EVIDENCE,
                        label=evidence.quote,
                        attributes={
                            "source_item_id": evidence.source_item_id,
                            "speaker": evidence.speaker,
                            "page": evidence.page,
                            "timestamp_ms": evidence.timestamp_ms,
                        },
                    ),
                )
                claim_evidence_edge_id = (
                    f"edge:{claim_node_id}:"
                    f"{GraphEdgeType.CLAIM_SUPPORTED_BY_EVIDENCE.value}:"
                    f"{evidence_node_id}"
                )
                edges[claim_evidence_edge_id] = ClaimGraphEdge(
                    edge_id=claim_evidence_edge_id,
                    edge_type=GraphEdgeType.CLAIM_SUPPORTED_BY_EVIDENCE,
                    source_node_id=claim_node_id,
                    target_node_id=evidence_node_id,
                )

        return ClaimGraphSnapshot(
            company_id=company.company_id,
            store_name=self._graph_store.store_name,
            synced_at=datetime.now(tz=UTC),
            nodes=[nodes[node_id] for node_id in sorted(nodes)],
            edges=[edges[edge_id] for edge_id in sorted(edges)],
        )
