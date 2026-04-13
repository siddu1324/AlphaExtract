from datetime import datetime
from enum import StrEnum

from pydantic import Field, computed_field

from app.schemas.base import ApiSchema

GraphAttributeValue = str | int | float | bool | None


class GraphNodeType(StrEnum):
    COMPANY = "company"
    SOURCE_ITEM = "source_item"
    CLAIM = "claim"
    TOPIC = "topic"
    EVIDENCE = "evidence"


class GraphEdgeType(StrEnum):
    COMPANY_HAS_SOURCE_ITEM = "company_has_source_item"
    COMPANY_HAS_CLAIM = "company_has_claim"
    CLAIM_ABOUT_TOPIC = "claim_about_topic"
    CLAIM_SUPPORTED_BY_SOURCE_ITEM = "claim_supported_by_source_item"
    CLAIM_SUPPORTED_BY_EVIDENCE = "claim_supported_by_evidence"


class ClaimGraphNode(ApiSchema):
    node_id: str
    node_type: GraphNodeType
    label: str
    attributes: dict[str, GraphAttributeValue] = Field(default_factory=dict)


class ClaimGraphEdge(ApiSchema):
    edge_id: str
    edge_type: GraphEdgeType
    source_node_id: str
    target_node_id: str
    attributes: dict[str, GraphAttributeValue] = Field(default_factory=dict)


class ClaimGraphSnapshot(ApiSchema):
    company_id: str
    store_name: str
    synced_at: datetime
    nodes: list[ClaimGraphNode]
    edges: list[ClaimGraphEdge]

    @computed_field
    @property
    def node_count(self) -> int:
        return len(self.nodes)

    @computed_field
    @property
    def edge_count(self) -> int:
        return len(self.edges)


class ClaimGraphResponse(ApiSchema):
    graph: ClaimGraphSnapshot
