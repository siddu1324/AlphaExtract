from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.claims import router as claims_router
from app.api.v1.endpoints.companies import router as companies_router
from app.api.v1.endpoints.contradictions import router as contradictions_router
from app.api.v1.endpoints.drift import router as drift_router
from app.api.v1.endpoints.graph import router as graph_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.ingestion import router as ingestion_router
from app.api.v1.endpoints.live import router as live_router
from app.api.v1.endpoints.ops import router as ops_router
from app.api.v1.endpoints.reports import router as reports_router
from app.api.v1.endpoints.watchlist import router as watchlist_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(claims_router)
router.include_router(companies_router)
router.include_router(contradictions_router)
router.include_router(drift_router)
router.include_router(graph_router)
router.include_router(health_router)
router.include_router(ingestion_router)
router.include_router(live_router)
router.include_router(ops_router)
router.include_router(reports_router)
router.include_router(watchlist_router)
