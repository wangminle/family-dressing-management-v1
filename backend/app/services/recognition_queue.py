from __future__ import annotations

import json

from sqlalchemy.orm import Session

from app.models import RecognitionJob


def create_job(db: Session, *, input_type: str) -> RecognitionJob:
    job = RecognitionJob(status="pending", input_type=input_type)
    db.add(job)
    db.flush()
    return job


def mark_analyzing(job: RecognitionJob) -> None:
    job.status = "analyzing"


def mark_ready(job: RecognitionJob, *, garment_id: int, result_json: str | None) -> None:
    job.status = "ready"
    job.garment_id = garment_id
    job.result_json = result_json
    job.error_message = None


def mark_failed(db: Session, *, input_type: str, error_message: str) -> RecognitionJob:
    job = RecognitionJob(status="failed", input_type=input_type, error_message=error_message)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def parse_result(job: RecognitionJob) -> dict | None:
    if not job.result_json:
        return None
    try:
        data = json.loads(job.result_json)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None
