from fastapi import APIRouter

from app.api.v1 import garments, health, intake, members, recognize, tags

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router, tags=["health"])
api_router.include_router(garments.router)
api_router.include_router(intake.router)
api_router.include_router(members.router)
api_router.include_router(recognize.router)
api_router.include_router(tags.router)
