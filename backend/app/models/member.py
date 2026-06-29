from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampUpdateMixin

if TYPE_CHECKING:
    from app.models.garment import Garment


class Member(Base, TimestampUpdateMixin):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="member", nullable=False)
    avatar_path: Mapped[str | None] = mapped_column(String(500))
    channel_bindings: Mapped[str | None] = mapped_column(Text)

    garments: Mapped[list[Garment]] = relationship(back_populates="member")
