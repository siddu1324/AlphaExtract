import json
from pathlib import Path

from app.adapters.graph.registry import build_claim_graph_store
from app.domain.models import Claim, Company, SourceItem
from app.repositories.in_memory import (
    InMemoryClaimRepository,
    InMemoryCompanyRepository,
    InMemorySourceItemRepository,
)
from app.services.graph_service import GraphService

ROOT_DIR = Path(__file__).resolve().parents[3]
FIXTURE_PATH = ROOT_DIR / "tests" / "fixtures" / "domain_entities.json"


def load_fixture() -> dict:
    return json.loads(FIXTURE_PATH.read_text())


def test_graph_service_syncs_deterministic_claim_graph_for_company() -> None:
    fixture = load_fixture()
    company = Company.model_validate(fixture["company"])
    source_items = [SourceItem.model_validate(item) for item in fixture["source_items"]]
    claims = [Claim.model_validate(item) for item in fixture["claims"]]
    service = GraphService(
        company_repository=InMemoryCompanyRepository([company]),
        source_item_repository=InMemorySourceItemRepository(source_items),
        claim_repository=InMemoryClaimRepository(claims),
        graph_store=build_claim_graph_store(),
    )

    graph = service.sync_company_graph("company_nvda")

    assert graph.node_count == 9
    assert graph.edge_count == 10
    node_ids = {node.node_id for node in graph.nodes}
    assert "company:company_nvda" in node_ids
    assert "source_item:source_q1_call" in node_ids
    assert "claim:claim_001" in node_ids
    assert "topic:company_nvda:ai-demand" in node_ids
    assert "evidence:evidence_001" in node_ids

    edge_pairs = {
        (edge.edge_type.value, edge.source_node_id, edge.target_node_id) for edge in graph.edges
    }
    assert (
        "company_has_claim",
        "company:company_nvda",
        "claim:claim_001",
    ) in edge_pairs
    assert (
        "claim_about_topic",
        "claim:claim_001",
        "topic:company_nvda:ai-demand",
    ) in edge_pairs
    assert (
        "claim_supported_by_source_item",
        "claim:claim_001",
        "source_item:source_q1_call",
    ) in edge_pairs
