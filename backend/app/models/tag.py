from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampUpdateMixin

if TYPE_CHECKING:
    from app.models.garment import Garment


class Tag(Base, TimestampUpdateMixin):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    color: Mapped[str | None] = mapped_column(String(20))

    garment_tags: Mapped[list[GarmentTag]] = relationship(back_populates="tag", cascade="all, delete-orphan")


class GarmentTag(Base):
    __tablename__ = "garment_tags"
    __table_args__ = (UniqueConstraint("garment_id", "tag_id", name="uq_garment_tags_garment_tag"),)

    garment_id: Mapped[int] = mapped_column(ForeignKey("garments.id", ondelete="CASCADE"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)

    garment: Mapped[Garment] = relationship(back_populates="garment_tags")
    tag: Mapped[Tag] = relationship(back_populates="garment_tags")
