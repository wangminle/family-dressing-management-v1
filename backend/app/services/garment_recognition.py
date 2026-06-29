from __future__ import annotations

import base64
import json
import re
from dataclasses import dataclass
from pathlib import Path

import httpx

from app.config import settings
from app.services.color_analysis import dominant_colors
from app.services.tag_normalizer import RecognitionResult, normalize_recognition
from app.services.yolo_detect import YoloDetectResult, crop_image, detect_garment


@dataclass
class RecognitionHints:
    name: str | None = None
    category: str | None = None
    sub_category: str | None = None
    hint_season: str | None = None
    hint_color: str | None = None
    brand: str | None = None
    notes: str | None = None
    page_title: str | None = None


VLM_PROMPT = """分析这张服装图片，只返回 JSON（不要 markdown），字段：
{
  "name": "简短中文名称",
  "category": "top|bottom|outerwear|dress|underwear|underpants|socks|shoes|accessory|sleepwear|sportswear|swimwear",
  "sub_category": "如 T恤/冲锋衣/皮肤衣/衬衫/短袖/秋衣/秋裤",
  "primary_color": "主色中文",
  "secondary_colors": ["辅色"],
  "seasons": ["spring|summer|autumn|winter|all_season"],
  "occasions": ["daily|commute|outdoor|formal|sport|home"],
  "material": "材质或null",
  "brand": "品牌或null",
  "description": "一句话描述",
  "confidence": 0.0-1.0
}"""


def _encode_image_b64(image_path: Path) -> str:
    return base64.b64encode(image_path.read_bytes()).decode("ascii")


def _parse_vlm_json(content: str) -> dict | None:
    text = content.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                return None
    return None


def _call_vlm(image_path: Path, hints: RecognitionHints) -> RecognitionResult | None:
    if not settings.vlm_base_url:
        return None

    hint_text = json.dumps(
        {k: v for k, v in hints.__dict__.items() if v},
        ensure_ascii=False,
    )
    payload = {
        "model": settings.vlm_model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"{VLM_PROMPT}\n用户补充: {hint_text}"},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{_encode_image_b64(image_path)}"},
                    },
                ],
            }
        ],
        "temperature": 0.2,
    }
    headers = {"Authorization": f"Bearer {settings.vlm_api_key}"}
    url = settings.vlm_base_url.rstrip("/") + "/chat/completions"
    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
    except Exception:
        return None

    data = _parse_vlm_json(content)
    if not data:
        return None

    return RecognitionResult(
        name=str(data.get("name") or hints.name or "未命名服装"),
        category=data.get("category") or hints.category,
        sub_category=data.get("sub_category") or hints.sub_category,
        primary_color=data.get("primary_color") or hints.hint_color,
        secondary_colors=list(data.get("secondary_colors") or []),
        seasons=list(data.get("seasons") or ([hints.hint_season] if hints.hint_season else [])),
        occasions=list(data.get("occasions") or []),
        material=data.get("material"),
        brand=data.get("brand") or hints.brand,
        description=data.get("description"),
        confidence=float(data.get("confidence") or 0.75),
        source="vlm",
        needs_confirmation=False,
        raw=data,
    )


def _heuristic_recognition(
    image_path: Path,
    hints: RecognitionHints,
    yolo: YoloDetectResult,
    colors: list[str],
) -> RecognitionResult:
    category = hints.category or yolo.category_hint
    sub_category = hints.sub_category
    if hints.page_title and not sub_category:
        for key in ("冲锋衣", "皮肤衣", "T恤", "短袖", "衬衫", "秋衣", "秋裤", "羽绒服", "风衣"):
            if key in hints.page_title:
                sub_category = key
                break
    primary = hints.hint_color or (colors[0] if colors else None)
    seasons = [hints.hint_season] if hints.hint_season else []
    name = hints.name or hints.page_title
    if not name:
        parts = [p for p in [primary, sub_category or category, "服装"] if p]
        name = "".join(parts[:3]) if parts else "未命名服装"

    return RecognitionResult(
        name=name,
        category=category,
        sub_category=sub_category,
        primary_color=primary,
        secondary_colors=colors[1:3],
        seasons=[s for s in seasons if s],
        brand=hints.brand,
        description=hints.notes,
        confidence=0.45 if yolo.detections else 0.35,
        source="heuristic+yolo+color",
        needs_confirmation=True,
        yolo_hint=yolo.message,
        raw={"yolo_model": yolo.model, "colors": colors},
    )


def recognize_garment_image(image_path: Path, hints: RecognitionHints | None = None) -> RecognitionResult:
    hints = hints or RecognitionHints()
    prepared = image_path

    yolo = detect_garment(prepared)
    analysis_path = prepared
    if yolo.crop_box:
        try:
            analysis_path = crop_image(prepared, yolo.crop_box)
        except Exception:
            analysis_path = prepared

    colors = dominant_colors(analysis_path)

    vlm_result = _call_vlm(analysis_path, hints)
    if vlm_result:
        vlm_result.yolo_hint = yolo.message
        return normalize_recognition(vlm_result)

    result = _heuristic_recognition(prepared, hints, yolo, colors)
    return normalize_recognition(result)
