from datetime import UTC, datetime

from app.adapters.graph.in_memory import InMemoryClaimGraphStore
from app.schemas.graph import (
    ClaimGraphEdge,
    ClaimGraphNode,
    ClaimGraphSnapshot,
    GraphEdgeType,
    GraphNodeType,
)


def test_in_memory_claim_graph_store_round_trips_snapshot() -> None:
    store = InMemoryClaimGraphStore()
    snapshot = ClaimGraphSnapshot(
        company_id="company_nvda",
        store_name=store.store_name,
        synced_at=datetime(2026, 4, 11, 21, 0, tzinfo=UTC),
        nodes=[
            ClaimGraphNode(
                node_id="company:company_nvda",
                node_type=GraphNodeType.COMPANY,
                label="NVIDIA Corporation",
            )
        ],
        edges=[
            ClaimGraphEdge(
                edge_id="edge:company:company_nvda:company_has_source_item:source_item:source_q1_call",
                edge_type=GraphEdgeType.COMPANY_HAS_SOURCE_ITEM,
                source_node_id="company:company_nvda",
                target_node_id="source_item:source_q1_call",
            )
        ],
    )

    store.put(snapshot)
    stored_snapshot = store.get("company_nvda")

    assert stored_snapshot == snapshot
    assert stored_snapshot is not None
    assert stored_snapshot.node_count == 1
    assert stored_snapshot.edge_count == 1
