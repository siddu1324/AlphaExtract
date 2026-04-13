# Decision Record 0003: Optional Neo4j Runtime Adapter

- Status: accepted
- Date: 2026-04-12

## Decision

Implement the real claim-graph persistence path as an optional Neo4j runtime adapter behind the existing graph store seam.

## Details

- `mock` remains the default graph store mode.
- `neo4j` mode dynamically builds a Neo4j driver-backed store.
- The Neo4j Python driver is treated as an optional dependency.
- Missing driver or missing connection settings surface as explicit `503` API responses.

## Rationale

- Local development and CI must stay runnable without a live Neo4j instance.
- `GraphService` should remain store-agnostic while runtime adapters are introduced incrementally.
- Optional dependency loading avoids forcing every environment to install or configure graph infrastructure up front.
