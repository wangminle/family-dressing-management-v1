from __future__ import annotations

from pathlib import Path

from app.config import settings


def remove_background(source_path: Path) -> Path | None:
    if not settings.enable_rembg:
        return None
    try:
        from rembg import remove
        from PIL import Image
    except ImportError:
        return None

    with Image.open(source_path) as img:
        result = remove(img)
        if result.mode != "RGBA":
            result = result.convert("RGBA")
        dest = source_path.with_name(f"{source_path.stem}_nobg.png")
        result.save(dest, format="PNG")
        return dest


def rembg_available() -> bool:
    if not settings.enable_rembg:
        return False
    try:
        import rembg  # noqa: F401

        return True
    except ImportError:
        return False
