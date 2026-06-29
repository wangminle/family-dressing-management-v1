from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampUpdateMixin

if TYPE_CHECKING:
    from app.models.member import Member
    from app.models.tag import GarmentTag


class Garment(Base, TimestampUpdateMixin):
    __tablename__ = "garments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    member_id: Mapped[int | None] = mapped_column(ForeignKey("members.id", ondelete="SET NULL"), index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    category: Mapped[str | None] = mapped_column(String(50), index=True)
    sub_category: Mapped[str | None] = mapped_column(String(100), index=True)
    primary_color: Mapped[str | None] = mapped_column(String(50), index=True)
    secondary_colors: Mapped[str | None] = mapped_column(Text)
    seasons: Mapped[str | None] = mapped_column(Text)
    occasions: Mapped[str | None] = mapped_column(Text)
    material: Mapped[str | None] = mapped_column(String(100))
    brand: Mapped[str | None] = mapped_column(String(100))
    size: Mapped[str | None] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    source: Mapped[str] = mapped_column(String(20), default="manual", nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(1000))
    image_path: Mapped[str | None] = mapped_column(String(500))
    original_image_path: Mapped[str | None] = mapped_column(String(500))
    thumbnail_path: Mapped[str | None] = mapped_column(String(500))
    recognition_json: Mapped[str | None] = mapped_column(Text)
    recognition_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    recognition_status: Mapped[str] = mapped_column(String(20), default="ready", nullable=False)
    recognition_confidence: Mapped[float | None] = mapped_column(Float)
    notes: Mapped[str | None] = mapped_column(Text)
    extra: Mapped[str | None] = mapped_column(Text)

    member: Mapped[Member | None] = relationship(back_populates="garments")
    garment_tags: Mapped[list[GarmentTag]] = relationship(back_populates="garment", cascade="all, delete-orphan")


class GarmentImage(Base, TimestampUpdateMixin):
    __tablename__ = "garment_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    garment_id: Mapped[int] = mapped_column(ForeignKey("garments.id", ondelete="CASCADE"), nullable=False, index=True)
    image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    image_type: Mapped[str] = mapped_column(String(20), default="detail", nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class TagVocab(Base):
    __tablename__ = "tag_vocab"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    dimension: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    value: Mapped[str] = mapped_column(String(100), nullable=False)
    label_zh: Mapped[str] = mapped_column(String(100), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class RecognitionJob(Base, TimestampUpdateMixin):
    __tablename__ = "recognition_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    garment_id: Mapped[int | None] = mapped_column(ForeignKey("garments.id", ondelete="SET NULL"), index=True)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    input_type: Mapped[str] = mapped_column(String(20), nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text)
    result_json: Mapped[str | None] = mapped_column(Text)
