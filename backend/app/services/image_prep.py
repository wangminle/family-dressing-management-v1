from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageOps


def prepare_image(source_path: Path, max_side: int = 1280) -> Path:
    with Image.open(source_path) as img:
        img = ImageOps.exif_transpose(img)
        img = img.convert("RGB")
        w, h = img.size
        if max(w, h) > max_side:
            scale = max_side / max(w, h)
            img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
        prepared = source_path.with_name(f"{source_path.stem}_prepared.jpg")
        img.save(prepared, format="JPEG", quality=90)
        return prepared
