from app.schemas.graph import ClaimGraphSnapshot


class InMemoryClaimGraphStore:
    store_name = "in-memory-claim-graph-store"

    def __init__(self) -> None:
        self._graphs: dict[str, ClaimGraphSnapshot] = {}

    def get(self, company_id: str) -> ClaimGraphSnapshot | None:
        return self._graphs.get(company_id)

    def put(self, graph: ClaimGraphSnapshot) -> ClaimGraphSnapshot:
        self._graphs[graph.company_id] = graph
        return graph
