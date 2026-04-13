from __future__ import annotations

from typing import TYPE_CHECKING

from app.adapters.graph.base import ClaimGraphStore
from app.adapters.graph.in_memory import InMemoryClaimGraphStore
from app.adapters.graph.neo4j import (
    Neo4jClaimGraphStore,
    Neo4jQueryDriver,
    Neo4jStoreConfig,
    build_default_neo4j_graph_store,
)

if TYPE_CHECKING:
    from app.core.config import Settings


def _normalize_mode(mode: str) -> str:
    normalized = mode.strip().lower()
    if normalized in {"stub-real", "neo4j-stub"}:
        return "neo4j"
    return normalized


def build_claim_graph_store(
    mode: str = "mock",
    settings: Settings | None = None,
    driver: Neo4jQueryDriver | None = None,
) -> ClaimGraphStore:
    normalized_mode = _normalize_mode(mode)

    if normalized_mode == "mock":
        return InMemoryClaimGraphStore()

    if normalized_mode == "neo4j":
        neo4j_config = Neo4jStoreConfig(
            uri=settings.neo4j_uri if settings is not None else None,
            username=settings.neo4j_username if settings is not None else None,
            password=settings.neo4j_password if settings is not None else None,
            database=settings.neo4j_database if settings is not None else "neo4j",
        )
        if driver is not None:
            return Neo4jClaimGraphStore(driver=driver, config=neo4j_config)
        return build_default_neo4j_graph_store(neo4j_config)

    msg = f"Unsupported graph store mode '{mode}'."
    raise ValueError(msg)
