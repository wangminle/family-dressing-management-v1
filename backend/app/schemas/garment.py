from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class GarmentBase(BaseModel):
    name: str
    member_id: int | None = None
    category: str | None = None
    sub_category: str | None = None
    primary_color: str | None = None
    secondary_colors: list[str] | None = None
    seasons: list[str] | None = None
    occasions: list[str] | None = None
    material: str | None = None
    brand: str | None = None
    size: str | None = None
    status: str = "active"
    notes: str | None = None


class GarmentCreate(GarmentBase):
    pass


class GarmentUpdate(BaseModel):
    name: str | None = None
    member_id: int | None = None
    category: str | None = None
    sub_category: str | None = None
    primary_color: str | None = None
    secondary_colors: list[str] | None = None
    seasons: list[str] | None = None
    occasions: list[str] | None = None
    material: str | None = None
    brand: str | None = None
    size: str | None = None
    status: str | None = None
    notes: str | None = None
    tags: list[str] | None = None


class GarmentOut(GarmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    source_url: str | None = None
    image_path: str | None = None
    original_image_path: str | None = None
    thumbnail_path: str | None = None
    recognition_confirmed: bool = False
    recognition_status: str = "ready"
    recognition_confidence: float | None = None
    recognition: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class GarmentListOut(BaseModel):
    items: list[GarmentOut]
    total: int


class IntakeRequest(BaseModel):
    url: str | None = None
    name: str | None = None
    member_id: int | None = None
    member_name: str | None = None
    category: str | None = None
    sub_category: str | None = None
    hint_season: str | None = None
    hint_color: str | None = None
    brand: str | None = None
    notes: str | None = None
    channel: str | None = None


class IntakeOut(BaseModel):
    action: str
    garment: GarmentOut
    message: str
    needs_confirmation: bool = False
    job_id: int | None = None
