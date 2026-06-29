from __future__ import annotations

import json

from sqlalchemy.orm import Session

from app.models import OperationLog


def log_operation(
    db: Session,
    *,
    action: str,
    member_id: int | None = None,
    channel: str | None = None,
    payload: dict | None = None,
    result: dict | None = None,
) -> None:
    db.add(
        OperationLog(
            member_id=member_id,
            channel=channel,
            action=action,
            payload=json.dumps(payload, ensure_ascii=False) if payload else None,
            result=json.dumps(result, ensure_ascii=False) if result else None,
        )
    )
