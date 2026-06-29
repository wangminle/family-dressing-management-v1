from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Garment
from app.services.background_removal import remove_background
from app.services.garment_recognition import RecognitionHints, recognize_garment_image
from app.services.image_prep import prepare_image
from app.services.members import resolve_member_id
from app.services.recognition_queue import create_job, mark_analyzing, mark_failed, mark_ready
from app.services.storage import save_original_image, save_processed_image, save_thumbnail
from app.services.tag_normalizer import RecognitionResult
from app.services.url_intake import download_url_image, fetch_url_metadata
from app.utils.db_errors import rollback_on_integrity
from app.utils.json_helpers import serialize_json_dict, serialize_json_list


@dataclass
class IntakeInput:
    image_path: Path | None = None
    url: str | None = None
    name: str | None = None
    member_id: int | None = None
    member_name: str | None = None
    category: str | None = None
    sub_category: str | None = None
    hint_season: str | None = None
    hint_color: str | None = None
    brand: str | None = None
    notes: str | None = None
    channel: str | None = None


@dataclass
class IntakeResult:
    action: str
    garment: Garment
    message: str
    needs_confirmation: bool = False
    job_id: int | None = None


def _apply_recognition(garment: Garment, rec: RecognitionResult) -> None:
    garment.name = rec.name
    garment.category = rec.category
    garment.sub_category = rec.sub_category
    garment.primary_color = rec.primary_color
    garment.secondary_colors = serialize_json_list(rec.secondary_colors)
    garment.seasons = serialize_json_list(rec.seasons)
    garment.occasions = serialize_json_list(rec.occasions)
    garment.material = rec.material
    if rec.brand:
        garment.brand = rec.brand
    garment.recognition_json = serialize_json_dict(rec.raw or {"source": rec.source, "description": rec.description})
    garment.recognition_confidence = rec.confidence
    garment.recognition_confirmed = not rec.needs_confirmation
    garment.recognition_status = "ready"


def intake_garment(db: Session, payload: IntakeInput) -> IntakeResult:
    if not payload.image_path and not payload.url:
        raise ValueError("请提供照片或购物链接")

    member_id = resolve_member_id(db, payload.member_id, payload.member_name)

    input_type = "photo" if payload.image_path else "url"
    job = create_job(db, input_type=input_type)
    mark_analyzing(job)

    page_title = None
    source_url = payload.url
    working_path: Path | None = payload.image_path

    try:
        if payload.url and not working_path:
            meta = fetch_url_metadata(payload.url)
            page_title = meta.title
            source_url = meta.url
            if not payload.brand and meta.brand:
                payload.brand = meta.brand
            working_path = download_url_image(meta)

        if not working_path or not working_path.exists():
            raise ValueError("无效的图片输入")

        prepared = prepare_image(working_path)
        original_rel = save_original_image(working_path)
        processed_path = prepared
        nobg = remove_background(prepared)
        if nobg:
            processed_path = nobg
        processed_rel = save_processed_image(processed_path)
        thumb_rel = save_thumbnail(processed_path)

        hints = RecognitionHints(
            name=payload.name,
            category=payload.category,
            sub_category=payload.sub_category,
            hint_season=payload.hint_season,
            hint_color=payload.hint_color,
            brand=payload.brand,
            notes=payload.notes,
            page_title=page_title,
        )
        rec = recognize_garment_image(processed_path, hints)

        garment = Garment(
            member_id=member_id,
            name=rec.name,
            source="url" if payload.url else "photo",
            source_url=source_url,
            original_image_path=original_rel,
            image_path=processed_rel,
            thumbnail_path=thumb_rel,
            recognition_status="analyzing",
            notes=payload.notes,
        )
        db.add(garment)
        db.flush()
        _apply_recognition(garment, rec)

        mark_ready(job, garment_id=garment.id, result_json=garment.recognition_json)
        db.commit()
        db.refresh(garment)
        db.refresh(job)

        msg = f"已登记「{garment.name}」"
        if garment.category:
            msg += f"（{garment.category}"
            if garment.sub_category:
                msg += f"/{garment.sub_category}"
            msg += "）"
        if rec.needs_confirmation:
            msg += "，请确认识别标签是否正确"

        return IntakeResult(
            action="created",
            garment=garment,
            message=msg,
            needs_confirmation=rec.needs_confirmation,
            job_id=job.id,
        )
    except Exception as exc:
        db.rollback()
        mark_failed(db, input_type=input_type, error_message=str(exc))
        raise ValueError(str(exc)) from exc


def confirm_garment(db: Session, garment_id: int) -> Garment:
    garment = db.get(Garment, garment_id)
    if not garment:
        raise ValueError("服装不存在")
    garment.recognition_confirmed = True
    db.commit()
    db.refresh(garment)
    return garment
