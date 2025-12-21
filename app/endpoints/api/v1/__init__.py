"""API v1 endpoints."""

from fastapi import APIRouter

from .assets import router as assets_router
from .assets import summaries_router as asset_summaries_router
from .assets import history_router as asset_history_router
from .assistant import router as assistant_router
from .profiles import router as profiles_router
from .statements import router as statements_router
from .transactions import analytics_router
from .transactions import router as transactions_router

# Main v1 router
router = APIRouter(prefix="/v1")

# Include all sub-routers
router.include_router(transactions_router)
router.include_router(analytics_router)
router.include_router(assets_router)
router.include_router(asset_summaries_router)
router.include_router(asset_history_router)
router.include_router(profiles_router)
router.include_router(assistant_router)
router.include_router(statements_router)
