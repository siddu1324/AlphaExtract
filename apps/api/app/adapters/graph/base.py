from __future__ import annotations

from typing import Protocol

from app.schemas.graph import ClaimGraphSnapshot


class ClaimGraphStore(Protocol):
    store_name: str

    def get(self, company_id: str) -> ClaimGraphSnapshot | None: ...

    def put(self, graph: ClaimGraphSnapshot) -> ClaimGraphSnapshot: ...
