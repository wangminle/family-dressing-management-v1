from __future__ import annotations

import shutil
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from app.config import settings
from app.utils.json_helpers import sanitize_filename_stem


def _unique_name(prefix: str) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{stamp}_{uuid4().hex[:8]}"


def save_original_image(source_path: Path, prefix: str = "orig") -> str | None:
    settings.originals_dir.mkdir(parents=True, exist_ok=True)
    suffix = source_path.suffix.lower() or ".jpg"
    dest = settings.originals_dir / f"{_unique_name(prefix)}{suffix}"
    try:
        shutil.copy2(source_path, dest)
        return str(dest.relative_to(settings.data_dir))
    except OSError:
        return None


def save_processed_image(source_path: Path, prefix: str = "proc") -> str | None:
    settings.processed_dir.mkdir(parents=True, exist_ok=True)
    suffix = source_path.suffix.lower() or ".jpg"
    dest = settings.processed_dir / f"{_unique_name(prefix)}{suffix}"
    try:
        shutil.copy2(source_path, dest)
        return str(dest.relative_to(settings.data_dir))
    except OSError:
        return None


def save_thumbnail(source_path: Path, prefix: str = "thumb", size: tuple[int, int] = (256, 256)) -> str | None:
    settings.thumbnails_dir.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image

        with Image.open(source_path) as img:
            img = img.convert("RGB")
            img.thumbnail(size)
            dest = settings.thumbnails_dir / f"{_unique_name(prefix)}.jpg"
            img.save(dest, format="JPEG", quality=85)
            return str(dest.relative_to(settings.data_dir))
    except Exception:
        return None


def download_image(image_url: str, prefix: str = "url") -> Path | None:
    settings.originals_dir.mkdir(parents=True, exist_ok=True)
    suffix = ".jpg"
    if "." in image_url.rsplit("/", 1)[-1]:
        suffix = "." + image_url.rsplit(".", 1)[-1].split("?")[0][:5]
    dest = settings.originals_dir / f"{_unique_name(prefix)}{suffix}"
    try:
        req = urllib.request.Request(image_url, headers={"User-Agent": settings.metadata_user_agent})
        with urllib.request.urlopen(req, timeout=20) as resp, open(dest, "wb") as out:
            shutil.copyfileobj(resp, out)
        return dest
    except Exception:
        return None


def resolve_data_path(relative_path: str | None) -> Path | None:
    if not relative_path:
        return None
    path = settings.data_dir / relative_path
    return path if path.exists() else None
