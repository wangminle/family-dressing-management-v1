from pydantic import BaseModel


class DetectBoxOut(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_name: str
    class_id: int


class DetectOut(BaseModel):
    model: str
    detections: list[DetectBoxOut]
    crop_used: bool
    message: str
