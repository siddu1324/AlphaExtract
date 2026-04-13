from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.adapters.graph.neo4j import (
    Neo4jClaimGraphStore,
    Neo4jStoreConfig,
    UnavailableNeo4jClaimGraphStore,
    build_default_neo4j_graph_store,
)
from app.adapters.graph.registry import build_claim_graph_store
from app.core.config import Settings
from app.dependencies import get_graph_service
from app.domain.models import Claim, Company, SourceItem
from app.main import create_app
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
from app.services.errors import ProviderConfigurationError
from app.services.graph_service import GraphService
from tests.test_graph_service import load_fixture


def build_snapshot() -> ClaimGraphSnapshot:
    return ClaimGraphSnapshot(
        company_id="company_nvda",
        store_name="neo4j-claim-graph-store",
        synced_at=datetime(2026, 4, 12, 1, 0, tzinfo=UTC),
        nodes=[
            ClaimGraphNode(
                node_id="company:company_nvda",
                node_type=GraphNodeType.COMPANY,
                label="NVIDIA Corporation",
                attributes={"ticker": "NVDA", "sector": "Semiconductors"},
            ),
            ClaimGraphNode(
                node_id="claim:claim_001",
                node_type=GraphNodeType.CLAIM,
                label="AI demand remained strong.",
                attributes={"topic": "AI demand", "quarter": "FY2026-Q2"},
            ),
        ],
        edges=[
            ClaimGraphEdge(
                edge_id="edge:company:company_nvda:company_has_claim:claim:claim_001",
                edge_type=GraphEdgeType.COMPANY_HAS_CLAIM,
                source_node_id="company:company_nvda",
                target_node_id="claim:claim_001",
                attributes={"weight": 1},
            )
        ],
    )


class FakeNeo4jDriver:
    def __init__(self, responses: list[tuple[list[dict[str, object]], object, list[str]]]) -> None:
        self._responses = responses
        self.calls: list[dict[str, object]] = []

    def execute_query(
        self,
        query_: str,
        parameters_: dict[str, object] | None = None,
        database_: str | None = None,
    ) -> tuple[list[dict[str, object]], object, list[str]]:
        self.calls.append(
            {
                "query": query_,
                "parameters": parameters_ or {},
                "database": database_,
            }
        )
        if self._responses:
            return self._responses.pop(0)
        return ([], None, [])


def test_neo4j_claim_graph_store_put_persists_snapshot_using_neo4j_queries() -> None:
    snapshot = build_snapshot()
    driver = FakeNeo4jDriver(
        responses=[
            ([], None, []),
            ([], None, []),
            ([], None, []),
            ([], None, []),
            ([], None, []),
        ]
    )
    store = Neo4jClaimGraphStore(
        driver=driver,
        config=Neo4jStoreConfig(
            uri="bolt://localhost:7687",
            username="neo4j",
            password="password",
            database="neo4j",
        ),
    )

    persisted = store.put(snapshot)

    assert persisted == snapshot
    assert len(driver.calls) == 5
    assert all(call["database"] == "neo4j" for call in driver.calls)
    assert any("nodes" in call["parameters"] for call in driver.calls)
    assert any("edges" in call["parameters"] for call in driver.calls)


def test_neo4j_claim_graph_store_get_normalizes_neo4j_records_to_snapshot() -> None:
    driver = FakeNeo4jDriver(
        responses=[
            (
                [
                    {
                        "store_name": "neo4j-claim-graph-store",
                        "synced_at": "2026-04-12T01:00:00+00:00",
                    }
                ],
                None,
                ["store_name", "synced_at"],
            ),
            (
                [
                    {
                        "node_id": "claim:claim_001",
                        "node_type": "claim",
                        "label": "AI demand remained strong.",
                        "attributes": {"topic": "AI demand", "quarter": "FY2026-Q2"},
                    },
                    {
                        "node_id": "company:company_nvda",
                        "node_type": "company",
                        "label": "NVIDIA Corporation",
                        "attributes": {"ticker": "NVDA", "sector": "Semiconductors"},
                    },
                ],
                None,
                ["node_id", "node_type", "label", "attributes"],
            ),
            (
                [
                    {
                        "edge_id": "edge:company:company_nvda:company_has_claim:claim:claim_001",
                        "edge_type": "company_has_claim",
                        "source_node_id": "company:company_nvda",
                        "target_node_id": "claim:claim_001",
                        "attributes": {"weight": 1},
                    }
                ],
                None,
                ["edge_id", "edge_type", "source_node_id", "target_node_id", "attributes"],
            ),
        ]
    )
    store = Neo4jClaimGraphStore(
        driver=driver,
        config=Neo4jStoreConfig(
            uri="bolt://localhost:7687",
            username="neo4j",
            password="password",
            database="neo4j",
        ),
    )

    snapshot = store.get("company_nvda")

    assert snapshot is not None
    assert snapshot.company_id == "company_nvda"
    assert snapshot.store_name == "neo4j-claim-graph-store"
    assert snapshot.node_count == 2
    assert snapshot.edge_count == 1
    assert [node.node_id for node in snapshot.nodes] == [
        "claim:claim_001",
        "company:company_nvda",
    ]


def test_build_default_neo4j_graph_store_returns_unavailable_store_when_driver_missing() -> None:
    config = Neo4jStoreConfig(
        uri="bolt://localhost:7687",
        username="neo4j",
        password="password",
        database="neo4j",
    )

    def fake_import_module(module_name: str) -> object:
        raise ModuleNotFoundError(module_name)

    store = build_default_neo4j_graph_store(config, import_module=fake_import_module)

    assert isinstance(store, UnavailableNeo4jClaimGraphStore)
    with pytest.raises(ProviderConfigurationError, match="neo4j"):
        store.get("company_nvda")


def test_build_claim_graph_store_uses_default_neo4j_runtime_builder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime_store = UnavailableNeo4jClaimGraphStore("runtime sentinel")

    def fake_build_default_neo4j_graph_store(config: Neo4jStoreConfig) -> object:
        assert config == Neo4jStoreConfig(
            uri="bolt://localhost:7687",
            username="neo4j",
            password="password",
            database="neo4j",
        )
        return runtime_store

    monkeypatch.setattr(
        "app.adapters.graph.registry.build_default_neo4j_graph_store",
        fake_build_default_neo4j_graph_store,
    )
    settings = Settings(
        _env_file=None,
        graph_store_mode="neo4j",
        neo4j_uri="bolt://localhost:7687",
        neo4j_username="neo4j",
        neo4j_password="password",
        neo4j_database="neo4j",
    )

    store = build_claim_graph_store(mode="neo4j", settings=settings)

    assert store is runtime_store


def test_graph_sync_route_returns_503_when_neo4j_store_is_unavailable() -> None:
    fixture = load_fixture()
    company = Company.model_validate(fixture["company"])
    source_items = [SourceItem.model_validate(item) for item in fixture["source_items"]]
    claims = [Claim.model_validate(item) for item in fixture["claims"]]
    app = create_app()
    graph_service = GraphService(
        company_repository=InMemoryCompanyRepository([company]),
        source_item_repository=InMemorySourceItemRepository(source_items),
        claim_repository=InMemoryClaimRepository(claims),
        graph_store=UnavailableNeo4jClaimGraphStore(
            "Neo4j graph store requires NEO4J_URI when GRAPH_STORE_MODE=neo4j."
        ),
    )

    app.dependency_overrides[get_graph_service] = lambda: graph_service
    client = TestClient(app)

    response = client.post("/api/v1/graph/company_nvda/sync")

    assert response.status_code == 503
    payload = response.json()
    assert payload["error"] == "Provider unavailable"
    assert "NEO4J_URI" in payload["details"]
    assert payload["status"] == 503
    assert payload["upstreamPath"] == "/api/v1/graph/company_nvda/sync"
