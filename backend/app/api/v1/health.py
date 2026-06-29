from fastapi import APIRouter, Response, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.db import SessionLocal
from app.schemas.common import ApiResponse, HealthOut
from app.services.background_removal import rembg_available
from app.services.yolo_detect import yolo_available

router = APIRouter()


@router.get("/health", response_model=ApiResponse)
def health_check(response: Response) -> ApiResponse:
    database = "connected"
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        database = "disconnected"
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return ApiResponse(
        data=HealthOut(
            app=settings.app_name,
            database=database,
            yolo_enabled=settings.enable_yolo,
            yolo_model=settings.yolo_model,
            yolo_available=yolo_available(),
            rembg_enabled=settings.enable_rembg,
            rembg_available=rembg_available(),
            vlm_configured=bool(settings.vlm_base_url),
        )
    )
