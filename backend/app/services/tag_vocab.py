from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import TagVocab

VOCAB_PATH = Path(__file__).resolve().parent.parent / "data" / "tag_vocab.json"

SEASON_ALIASES = {
    "春": "spring",
    "春季": "spring",
    "春装": "spring",
    "夏": "summer",
    "夏季": "summer",
    "夏装": "summer",
    "秋": "autumn",
    "秋季": "autumn",
    "秋装": "autumn",
    "冬": "winter",
    "冬季": "winter",
    "冬装": "winter",
    "四季": "all_season",
}

CATEGORY_ALIASES = {
    "上装": "top",
    "下装": "bottom",
    "外套": "outerwear",
    "连衣裙": "dress",
    "内衣": "underwear",
    "内裤": "underpants",
    "袜子": "socks",
    "鞋": "shoes",
    "配饰": "accessory",
    "睡衣": "sleepwear",
    "运动装": "sportswear",
    "泳装": "swimwear",
}


def seed_tag_vocab(db: Session) -> int:
    existing = db.scalar(select(TagVocab.id).limit(1))
    if existing:
        return 0
    if not VOCAB_PATH.exists():
        return 0
    rows = json.loads(VOCAB_PATH.read_text(encoding="utf-8"))
    count = 0
    for row in rows:
        db.add(TagVocab(**row))
        count += 1
    db.commit()
    return count


def list_vocab(db: Session, dimension: str | None = None) -> list[TagVocab]:
    stmt = select(TagVocab).order_by(TagVocab.dimension, TagVocab.sort_order)
    if dimension:
        stmt = stmt.where(TagVocab.dimension == dimension)
    return list(db.scalars(stmt).all())


def normalize_season(value: str | None) -> str | None:
    if not value:
        return None
    raw = value.strip()
    if raw in SEASON_ALIASES:
        return SEASON_ALIASES[raw]
    lowered = raw.lower()
    if lowered in {"spring", "summer", "autumn", "winter", "all_season"}:
        return lowered
    return raw


def normalize_category(value: str | None) -> str | None:
    if not value:
        return None
    raw = value.strip()
    if raw in CATEGORY_ALIASES:
        return CATEGORY_ALIASES[raw]
    lowered = raw.lower()
    if lowered in CATEGORY_ALIASES.values():
        return lowered
    return raw


def normalize_color(value: str | None) -> str | None:
    if not value:
        return None
    return value.strip()


def normalize_sub_category(value: str | None) -> str | None:
    if not value:
        return None
    return value.strip()
