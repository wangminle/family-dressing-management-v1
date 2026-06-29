from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

COLOR_LABELS: list[tuple[str, tuple[int, int, int]]] = [
    ("黑", (20, 20, 20)),
    ("白", (240, 240, 240)),
    ("灰", (128, 128, 128)),
    ("米", (220, 210, 190)),
    ("藏青", (30, 40, 80)),
    ("蓝", (50, 90, 200)),
    ("绿", (40, 140, 80)),
    ("红", (200, 50, 50)),
    ("粉", (240, 160, 180)),
    ("黄", (230, 200, 60)),
    ("橙", (230, 130, 50)),
    ("紫", (130, 70, 160)),
    ("棕", (120, 80, 50)),
]


def _rgb_distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return float(np.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))))


def dominant_colors(image_path: Path, k: int = 3) -> list[str]:
    with Image.open(image_path) as img:
        img = img.convert("RGB").resize((128, 128))
        pixels = np.array(img).reshape(-1, 3)

    if len(pixels) == 0:
        return []

    sample = pixels[:: max(1, len(pixels) // 500)]
    centers = sample[:k].astype(float)
    for _ in range(8):
        distances = np.linalg.norm(sample[:, None, :] - centers[None, :, :], axis=2)
        labels = distances.argmin(axis=1)
        for idx in range(k):
            cluster = sample[labels == idx]
            if len(cluster):
                centers[idx] = cluster.mean(axis=0)

    colors: list[str] = []
    for center in centers:
        rgb = tuple(int(x) for x in center)
        label = min(COLOR_LABELS, key=lambda item: _rgb_distance(rgb, item[1]))[0]
        if label not in colors:
            colors.append(label)
    return colors
