from app.schemas.graph import ClaimGraphSnapshot


class Neo4jClaimGraphStoreStub:
    store_name = "neo4j-claim-graph-store-stub"

    def get(self, company_id: str) -> ClaimGraphSnapshot | None:
        msg = "Neo4j claim graph retrieval is not implemented yet."
        raise NotImplementedError(msg)

    def put(self, graph: ClaimGraphSnapshot) -> ClaimGraphSnapshot:
        msg = "Neo4j claim graph persistence is not implemented yet."
        raise NotImplementedError(msg)
