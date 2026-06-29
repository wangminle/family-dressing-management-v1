from typing import Any

from pydantic import BaseModel, ConfigDict


class ApiResponse(BaseModel):
    ok: bool = True
    data: Any | None = None
    error: str | None = None


class HealthOut(BaseModel):
    status: str = "ok"
    app: str
    database: str = "connected"
    yolo_enabled: bool = False
    yolo_model: str = "yolo26n.pt"
    yolo_available: bool = False
    rembg_enabled: bool = False
    rembg_available: bool = False
    vlm_configured: bool = False
