import tempfile
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import settings
from app.schemas.common import ApiResponse
from app.schemas.recognize import DetectBoxOut, DetectOut
from app.services.image_prep import prepare_image
from app.services.yolo_detect import detect_garment

router = APIRouter(prefix="/recognize", tags=["recognize"])


@router.post("/detect", response_model=ApiResponse)
async def detect(image: UploadFile = File(...)) -> ApiResponse:
    if not settings.enable_yolo:
        raise HTTPException(status_code=503, detail="YOLO 检测未启用")

    suffix = Path(image.filename or "upload.jpg").suffix or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        temp_path = Path(tmp.name)
        temp_path.write_bytes(await image.read())

    prepared: Path | None = None
    try:
        prepared = prepare_image(temp_path)
        result = detect_garment(prepared)
    finally:
        temp_path.unlink(missing_ok=True)
        if prepared and prepared.exists():
            prepared.unlink(missing_ok=True)

    data = DetectOut(
        model=result.model,
        detections=[
            DetectBoxOut(
                x1=d.x1,
                y1=d.y1,
                x2=d.x2,
                y2=d.y2,
                confidence=d.confidence,
                class_name=d.class_name,
                class_id=d.class_id,
            )
            for d in result.detections
        ],
        crop_used=result.crop_box is not None,
        message=result.message,
    )
    return ApiResponse(data=data.model_dump())
