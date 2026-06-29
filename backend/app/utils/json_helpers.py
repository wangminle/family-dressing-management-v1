import json
import re
from typing import Any


def serialize_json_list(values: list[str] | None) -> str | None:
    if not values:
        return None
    cleaned = [v.strip() for v in values if v and v.strip()]
    return json.dumps(cleaned, ensure_ascii=False) if cleaned else None


def deserialize_json_list(raw: str | None) -> list[str] | None:
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if isinstance(data, list):
        return [str(x) for x in data]
    return None


def serialize_json_dict(data: dict[str, Any] | None) -> str | None:
    if not data:
        return None
    return json.dumps(data, ensure_ascii=False)


def deserialize_json_dict(raw: str | None) -> dict[str, Any] | None:
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def sanitize_filename_stem(name: str, max_len: int = 80) -> str:
    stem = re.sub(r"[^\w\-.]+", "_", name.strip(), flags=re.UNICODE)
    stem = stem.strip("._") or "garment"
    return stem[:max_len]
