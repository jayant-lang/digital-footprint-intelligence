from fastapi import APIRouter
from app.api.v1.audit import router as audit_router
from app.api.v1.health import router as health_router
from app.api.v1.runs import router as runs_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(runs_router)
api_v1_router.include_router(audit_router)
