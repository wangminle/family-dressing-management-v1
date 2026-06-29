from __future__ import annotations

from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Garment, Tag, GarmentTag
from app.services.members import resolve_member_id
from app.services.tag_vocab import normalize_category, normalize_season
from app.utils.db_errors import rollback_on_integrity
from app.utils.json_helpers import serialize_json_list



def get_garment(db: Session, garment_id: int) -> Garment | None:
    return db.get(Garment, garment_id)


def update_garment(db: Session, garment: Garment, updates: dict) -> Garment:
    tags = updates.pop("tags", None)
    for key, value in updates.items():
        if value is None:
            continue
        if key in {"secondary_colors", "occasions"}:
            setattr(garment, key, serialize_json_list(value))
        elif key == "seasons":
            normalized = [normalize_season(v) or v for v in value] if isinstance(value, list) else value
            setattr(garment, key, serialize_json_list(normalized) if isinstance(normalized, list) else normalized)
        elif key == "category":
            setattr(garment, key, normalize_category(value))
        else:
            setattr(garment, key, value)

    if tags is not None:
        _replace_tags(db, garment, tags)

    try:
        db.commit()
    except IntegrityError as exc:
        raise rollback_on_integrity(db, exc) from exc
    db.refresh(garment)
    return garment


def _replace_tags(db: Session, garment: Garment, tags: list[str]) -> None:
    garment.garment_tags.clear()
    db.flush()
    for tag_name in tags:
        clean = tag_name.strip()
        if not clean:
            continue
        tag = db.scalar(select(Tag).where(Tag.name == clean))
        if not tag:
            tag = Tag(name=clean)
            db.add(tag)
            db.flush()
        db.add(GarmentTag(garment_id=garment.id, tag_id=tag.id))


def delete_garment(db: Session, garment: Garment) -> None:
    db.delete(garment)
    db.commit()


def list_garments(
    db: Session,
    *,
    keyword: str | None = None,
    category: str | None = None,
    season: str | None = None,
    color: str | None = None,
    member_id: int | None = None,
    status: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[Garment], int]:
    stmt = select(Garment)
    count_stmt = select(func.count()).select_from(Garment)
    conditions = []

    if keyword:
        pattern = f"%{keyword.strip()}%"
        conditions.append(
            or_(
                Garment.name.ilike(pattern),
                Garment.sub_category.ilike(pattern),
                Garment.brand.ilike(pattern),
            )
        )
    if category:
        conditions.append(Garment.category == normalize_category(category))
    if season:
        norm = normalize_season(season) or season
        conditions.append(Garment.seasons.ilike(f'%{norm}%'))
    if color:
        conditions.append(
            or_(Garment.primary_color.ilike(f"%{color.strip()}%"), Garment.secondary_colors.ilike(f'%{color.strip()}%'))
        )
    if member_id is not None:
        conditions.append(Garment.member_id == member_id)
    if status:
        conditions.append(Garment.status == status)

    if conditions:
        combined = conditions[0] if len(conditions) == 1 else and_(*conditions)
        stmt = stmt.where(combined)
        count_stmt = count_stmt.where(combined)

    total = db.scalar(count_stmt) or 0
    items = list(db.scalars(stmt.order_by(Garment.updated_at.desc()).offset(offset).limit(limit)).all())
    return items, total
