from __future__ import annotations

from dataclasses import dataclass, field

from app.services.tag_vocab import (
    normalize_category,
    normalize_color,
    normalize_season,
    normalize_sub_category,
)


@dataclass
class RecognitionResult:
    name: str
    category: str | None = None
    sub_category: str | None = None
    primary_color: str | None = None
    secondary_colors: list[str] = field(default_factory=list)
    seasons: list[str] = field(default_factory=list)
    occasions: list[str] = field(default_factory=list)
    material: str | None = None
    brand: str | None = None
    description: str | None = None
    confidence: float = 0.5
    source: str = "heuristic"
    needs_confirmation: bool = True
    yolo_hint: str | None = None
    raw: dict | None = None


def normalize_recognition(result: RecognitionResult) -> RecognitionResult:
    result.category = normalize_category(result.category)
    result.sub_category = normalize_sub_category(result.sub_category)
    result.primary_color = normalize_color(result.primary_color)
    result.secondary_colors = [c for c in (normalize_color(c) for c in result.secondary_colors) if c]
    result.seasons = [s for s in (normalize_season(s) for s in result.seasons) if s]
    if not result.name.strip():
        parts = [p for p in [result.primary_color, result.sub_category or result.category, "服装"] if p]
        result.name = "".join(parts[:3]) if parts else "未命名服装"
    return result
