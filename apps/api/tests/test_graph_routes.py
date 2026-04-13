from fastapi.testclient import TestClient

from app.main import create_app


def create_client() -> TestClient:
    return TestClient(create_app())


def test_graph_sync_route_persists_and_returns_company_graph() -> None:
    client = create_client()

    sync_response = client.post("/api/v1/graph/company_nvda/sync")
    assert sync_response.status_code == 200

    synced_graph = sync_response.json()["graph"]
    assert synced_graph["company_id"] == "company_nvda"
    assert synced_graph["node_count"] == 9
    assert synced_graph["edge_count"] == 10

    get_response = client.get("/api/v1/graph/company_nvda")
    assert get_response.status_code == 200
    stored_graph = get_response.json()["graph"]

    assert stored_graph["company_id"] == "company_nvda"
    assert stored_graph["nodes"] == synced_graph["nodes"]
    assert stored_graph["edges"] == synced_graph["edges"]
