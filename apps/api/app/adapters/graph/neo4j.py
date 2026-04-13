from __future__ import annotations

import importlib
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

from app.schemas.graph import (
    ClaimGraphEdge,
    ClaimGraphNode,
    ClaimGraphSnapshot,
    GraphEdgeType,
    GraphNodeType,
)
from app.services.errors import ProviderConfigurationError

DELETE_SNAPSHOT_QUERY = """
MATCH (snapshot:ClaimGraphSnapshotRoot {company_id: $company_id})
DETACH DELETE snapshot
"""

DELETE_GRAPH_NODES_QUERY = """
MATCH (node:ClaimGraphNode {company_id: $company_id})
DETACH DELETE node
"""

UPSERT_SNAPSHOT_QUERY = """
MERGE (snapshot:ClaimGraphSnapshotRoot {company_id: $company_id})
SET snapshot.store_name = $store_name,
    snapshot.synced_at = $synced_at
"""

UPSERT_NODES_QUERY = """
UNWIND $nodes AS node
CREATE (graph_node:ClaimGraphNode {
  company_id: $company_id,
  node_id: node.node_id,
  node_type: node.node_type,
  display_label: node.label,
  attributes: coalesce(node.attributes, {})
})
"""

UPSERT_EDGES_QUERY = """
UNWIND $edges AS edge
MATCH (source:ClaimGraphNode {company_id: $company_id, node_id: edge.source_node_id})
MATCH (target:ClaimGraphNode {company_id: $company_id, node_id: edge.target_node_id})
CREATE (source)-[relationship:GRAPH_EDGE {
  company_id: $company_id,
  edge_id: edge.edge_id,
  edge_type: edge.edge_type,
  attributes: coalesce(edge.attributes, {})
}]->(target)
"""

GET_SNAPSHOT_QUERY = """
MATCH (snapshot:ClaimGraphSnapshotRoot {company_id: $company_id})
RETURN snapshot.store_name AS store_name,
       snapshot.synced_at AS synced_at
"""

GET_NODES_QUERY = """
MATCH (node:ClaimGraphNode {company_id: $company_id})
RETURN node.node_id AS node_id,
       node.node_type AS node_type,
       node.display_label AS label,
       node.attributes AS attributes
ORDER BY node.node_id
"""

GET_EDGES_QUERY = """
MATCH (source:ClaimGraphNode {company_id: $company_id})
      -[edge:GRAPH_EDGE {company_id: $company_id}]->
      (target:ClaimGraphNode {company_id: $company_id})
RETURN edge.edge_id AS edge_id,
       edge.edge_type AS edge_type,
       source.node_id AS source_node_id,
       target.node_id AS target_node_id,
       edge.attributes AS attributes
ORDER BY edge.edge_id
"""


@dataclass(slots=True, frozen=True)
class Neo4jStoreConfig:
    uri: str | None
    username: str | None
    password: str | None
    database: str


class Neo4jQueryDriver(Protocol):
    def execute_query(
        self,
        query_: str,
        parameters_: dict[str, object] | None = None,
        database_: str | None = None,
    ) -> tuple[list[object], object, list[str]]: ...


ImportModule = Callable[[str], Any]


def _coerce_record(record: object) -> Mapping[str, object]:
    if isinstance(record, Mapping):
        return record

    data = getattr(record, "data", None)
    if callable(data):
        data_result = data()
        if isinstance(data_result, Mapping):
            return data_result

    msg = "Neo4j graph store returned an unsupported record type."
    raise ProviderConfigurationError(msg)


def _parse_synced_at(value: object) -> datetime:
    if isinstance(value, datetime):
        return value

    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value)
        except ValueError as error:
            msg = "Neo4j graph store returned an invalid synced_at value."
            raise ProviderConfigurationError(msg) from error

    msg = "Neo4j graph store returned an invalid synced_at value."
    raise ProviderConfigurationError(msg)


class UnavailableNeo4jClaimGraphStore:
    store_name = "neo4j-claim-graph-store"

    def __init__(self, reason: str | None = None) -> None:
        self._reason = reason

    def get(self, company_id: str) -> ClaimGraphSnapshot | None:
        del company_id
        raise ProviderConfigurationError(self._reason or self._missing_config_message())

    def put(self, graph: ClaimGraphSnapshot) -> ClaimGraphSnapshot:
        del graph
        raise ProviderConfigurationError(self._reason or self._missing_config_message())

    @staticmethod
    def _missing_config_message() -> str:
        return "Neo4j graph store requires NEO4J_URI when GRAPH_STORE_MODE=neo4j."


class Neo4jClaimGraphStore:
    store_name = "neo4j-claim-graph-store"

    def __init__(self, driver: Neo4jQueryDriver, config: Neo4jStoreConfig) -> None:
        self._driver = driver
        self._config = config

    def get(self, company_id: str) -> ClaimGraphSnapshot | None:
        metadata_records, _, _ = self._driver.execute_query(
            GET_SNAPSHOT_QUERY,
            parameters_={"company_id": company_id},
            database_=self._config.database,
        )
        if not metadata_records:
            return None

        metadata = _coerce_record(metadata_records[0])
        nodes_records, _, _ = self._driver.execute_query(
            GET_NODES_QUERY,
            parameters_={"company_id": company_id},
            database_=self._config.database,
        )
        edges_records, _, _ = self._driver.execute_query(
            GET_EDGES_QUERY,
            parameters_={"company_id": company_id},
            database_=self._config.database,
        )

        nodes = [
            ClaimGraphNode(
                node_id=str(record_data["node_id"]),
                node_type=GraphNodeType(str(record_data["node_type"])),
                label=str(record_data["label"]),
                attributes=dict(record_data.get("attributes") or {}),
            )
            for record in nodes_records
            for record_data in [_coerce_record(record)]
        ]
        edges = [
            ClaimGraphEdge(
                edge_id=str(record_data["edge_id"]),
                edge_type=GraphEdgeType(str(record_data["edge_type"])),
                source_node_id=str(record_data["source_node_id"]),
                target_node_id=str(record_data["target_node_id"]),
                attributes=dict(record_data.get("attributes") or {}),
            )
            for record in edges_records
            for record_data in [_coerce_record(record)]
        ]

        return ClaimGraphSnapshot(
            company_id=company_id,
            store_name=str(metadata["store_name"]),
            synced_at=_parse_synced_at(metadata["synced_at"]),
            nodes=nodes,
            edges=edges,
        )

    def put(self, graph: ClaimGraphSnapshot) -> ClaimGraphSnapshot:
        parameters = {"company_id": graph.company_id}
        self._driver.execute_query(
            DELETE_SNAPSHOT_QUERY,
            parameters_=parameters,
            database_=self._config.database,
        )
        self._driver.execute_query(
            DELETE_GRAPH_NODES_QUERY,
            parameters_=parameters,
            database_=self._config.database,
        )
        self._driver.execute_query(
            UPSERT_SNAPSHOT_QUERY,
            parameters_={
                **parameters,
                "store_name": graph.store_name,
                "synced_at": graph.synced_at.isoformat(),
            },
            database_=self._config.database,
        )

        if graph.nodes:
            self._driver.execute_query(
                UPSERT_NODES_QUERY,
                parameters_={
                    **parameters,
                    "nodes": [node.model_dump(mode="json") for node in graph.nodes],
                },
                database_=self._config.database,
            )

        if graph.edges:
            self._driver.execute_query(
                UPSERT_EDGES_QUERY,
                parameters_={
                    **parameters,
                    "edges": [edge.model_dump(mode="json") for edge in graph.edges],
                },
                database_=self._config.database,
            )

        return graph


def build_default_neo4j_graph_store(
    config: Neo4jStoreConfig,
    import_module: ImportModule = importlib.import_module,
) -> Neo4jClaimGraphStore | UnavailableNeo4jClaimGraphStore:
    if not config.uri:
        return UnavailableNeo4jClaimGraphStore(
            "Neo4j graph store requires NEO4J_URI when GRAPH_STORE_MODE=neo4j."
        )
    if not config.username:
        return UnavailableNeo4jClaimGraphStore(
            "Neo4j graph store requires NEO4J_USERNAME when GRAPH_STORE_MODE=neo4j."
        )
    if not config.password:
        return UnavailableNeo4jClaimGraphStore(
            "Neo4j graph store requires NEO4J_PASSWORD when GRAPH_STORE_MODE=neo4j."
        )

    try:
        neo4j_module = import_module("neo4j")
        graph_database = neo4j_module.GraphDatabase
    except (AttributeError, ModuleNotFoundError):
        return UnavailableNeo4jClaimGraphStore(
            "Neo4j graph store requires the neo4j Python driver. "
            "Install the 'neo4j' package or switch GRAPH_STORE_MODE=mock."
        )

    driver = graph_database.driver(
        config.uri,
        auth=(config.username, config.password),
    )
    return Neo4jClaimGraphStore(driver=driver, config=config)
