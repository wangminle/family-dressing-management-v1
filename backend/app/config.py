from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Home Wardrobe API"
    debug: bool = False
    database_url: str = "sqlite:///./data/wardrobe.db"
    data_dir: Path = Path("./data")
    metadata_user_agent: str = "home-wardrobe/1.0"

    # 轻量检测模型（ultralytics 包统一加载，见 https://github.com/ultralytics/ultralytics ）
    # 默认 yolo26n.pt：YOLO26 Nano，约 5.3MB，当前官方最小/最快（docs.ultralytics.com/models/yolo26）
    # 备选 yolov5n.pt：YOLOv5 Nano，约 4MB（https://github.com/ultralytics/yolov5 ）
    yolo_model: str = "yolo26n.pt"
    yolo_confidence: float = 0.25
    enable_yolo: bool = True
    enable_rembg: bool = False

    vlm_base_url: str | None = None
    vlm_api_key: str = "ollama"
    vlm_model: str = "llava"

    @property
    def garments_dir(self) -> Path:
        return self.data_dir / "garments"

    @property
    def originals_dir(self) -> Path:
        return self.garments_dir / "originals"

    @property
    def processed_dir(self) -> Path:
        return self.garments_dir / "processed"

    @property
    def thumbnails_dir(self) -> Path:
        return self.garments_dir / "thumbnails"

    @property
    def attachments_dir(self) -> Path:
        return self.data_dir / "attachments"

    @property
    def yolo_weights_dir(self) -> Path:
        return self.data_dir / "models"


settings = Settings()
