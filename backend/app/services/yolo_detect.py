from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.config import settings

# 模型来源：
# - ultralytics/ultralytics → yolo26n.pt（默认，约 5.3MB，2026 最新 Nano）
# - ultralytics/yolov5      → yolov5n.pt（备选，约 4MB，旧版 Nano，同 pip 包加载）
# 预训练权重均为 COCO 80 类；平铺衣物图可能无检测框，pipeline 会回退整图分析。
COCO_GARMENT_HINTS: dict[str, str] = {
    "person": "top",
    "tie": "accessory",
    "handbag": "accessory",
    "backpack": "accessory",
    "umbrella": "accessory",
    "suitcase": "accessory",
}


@dataclass
class YoloDetection:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_name: str
    class_id: int


@dataclass
class YoloDetectResult:
    model: str
    detections: list[YoloDetection]
    crop_box: tuple[int, int, int, int] | None
    category_hint: str | None
    message: str


_model_instance = None


def _load_model():
    global _model_instance
    if _model_instance is not None:
        return _model_instance
    from ultralytics import YOLO

    settings.yolo_weights_dir.mkdir(parents=True, exist_ok=True)
    _model_instance = YOLO(settings.yolo_model)
    return _model_instance


def yolo_available() -> bool:
    if not settings.enable_yolo:
        return False
    try:
        import ultralytics  # noqa: F401

        return True
    except ImportError:
        return False


def detect_garment(image_path: Path) -> YoloDetectResult:
    if not settings.enable_yolo:
        return YoloDetectResult(
            model=settings.yolo_model,
            detections=[],
            crop_box=None,
            category_hint=None,
            message="YOLO 已禁用",
        )

    try:
        model = _load_model()
        results = model.predict(
            source=str(image_path),
            conf=settings.yolo_confidence,
            verbose=False,
        )
    except Exception as exc:
        return YoloDetectResult(
            model=settings.yolo_model,
            detections=[],
            crop_box=None,
            category_hint=None,
            message=f"YOLO 推理失败: {exc}",
        )

    detections: list[YoloDetection] = []
    best: YoloDetection | None = None

    if results:
        boxes = results[0].boxes
        names = results[0].names or {}
        if boxes is not None:
            for box in boxes:
                cls_id = int(box.cls.item())
                class_name = names.get(cls_id, str(cls_id))
                conf = float(box.conf.item())
                xyxy = box.xyxy[0].tolist()
                det = YoloDetection(
                    x1=xyxy[0],
                    y1=xyxy[1],
                    x2=xyxy[2],
                    y2=xyxy[3],
                    confidence=conf,
                    class_name=class_name,
                    class_id=cls_id,
                )
                detections.append(det)
                if best is None or det.confidence > best.confidence:
                    best = det

    crop_box = None
    category_hint = None
    if best and best.confidence >= settings.yolo_confidence:
        crop_box = (int(best.x1), int(best.y1), int(best.x2), int(best.y2))
        category_hint = COCO_GARMENT_HINTS.get(best.class_name)

    msg = f"检测到 {len(detections)} 个目标"
    if best:
        msg += f"，最佳: {best.class_name} ({best.confidence:.2f})"

    return YoloDetectResult(
        model=settings.yolo_model,
        detections=detections,
        crop_box=crop_box,
        category_hint=category_hint,
        message=msg,
    )


def crop_image(image_path: Path, box: tuple[int, int, int, int]) -> Path:
    from PIL import Image

    x1, y1, x2, y2 = box
    with Image.open(image_path) as img:
        cropped = img.crop((max(0, x1), max(0, y1), min(img.width, x2), min(img.height, y2)))
        dest = image_path.with_name(f"{image_path.stem}_crop.jpg")
        cropped.convert("RGB").save(dest, format="JPEG", quality=90)
        return dest
