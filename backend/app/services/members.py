from __future__ import annotations

import json
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Member, RecognitionJob
from app.schemas.member import MemberBind
from app.utils.db_errors import rollback_on_integrity


@dataclass
class MemberBindResult:
    member: Member
    message: str


def resolve_member_id(db: Session, member_id: int | None, member_name: str | None) -> int | None:
    if member_id is not None:
        if not db.get(Member, member_id):
            raise ValueError(f"成员 ID {member_id} 不存在")
        return member_id
    if member_name:
        member = db.scalar(select(Member).where(Member.name == member_name.strip()))
        if not member:
            raise ValueError(f"成员「{member_name}」不存在")
        return member.id
    return None


def list_members(db: Session) -> list[Member]:
    return list(db.scalars(select(Member).order_by(Member.id)).all())


def create_member(db: Session, name: str, role: str = "member") -> Member:
    member = Member(name=name.strip(), role=role)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def seed_default_member(db: Session) -> int:
    existing = db.scalar(select(Member.id).limit(1))
    if existing:
        return 0
    db.add(Member(name="默认用户", role="owner"))
    db.commit()
    return 1


def bind_member_channel(db: Session, payload: MemberBind) -> MemberBindResult:
    member = db.get(Member, payload.member_id)
    if not member:
        raise ValueError(f"成员 ID {payload.member_id} 不存在")

    bindings: dict[str, str] = {}
    if member.channel_bindings:
        try:
            parsed = json.loads(member.channel_bindings)
            if isinstance(parsed, dict):
                bindings = {str(k): str(v) for k, v in parsed.items()}
        except json.JSONDecodeError:
            bindings = {}

    bindings[payload.channel] = payload.external_user_id
    member.channel_bindings = json.dumps(bindings, ensure_ascii=False)

    try:
        db.commit()
    except IntegrityError as exc:
        raise rollback_on_integrity(db, exc) from exc
    db.refresh(member)
    return MemberBindResult(
        member=member,
        message=f"成员 {member.name} 已绑定 {payload.channel}",
    )
