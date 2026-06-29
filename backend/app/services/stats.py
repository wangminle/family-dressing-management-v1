from __future__ import annotations

import json

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Garment, Member
from app.schemas.stats import StatsOut


def compute_stats(db: Session) -> StatsOut:
    garments = list(db.scalars(select(Garment)).all())
    members = {m.id: m.name for m in db.scalars(select(Member)).all()}

    by_category: dict[str, int] = {}
    by_season: dict[str, int] = {}
    by_color: dict[str, int] = {}
    by_member: dict[str, int] = {}
    unconfirmed = 0

    for g in garments:
        if g.category:
            by_category[g.category] = by_category.get(g.category, 0) + 1
        if g.primary_color:
            by_color[g.primary_color] = by_color.get(g.primary_color, 0) + 1
        if g.seasons:
            try:
                seasons = json.loads(g.seasons)
            except json.JSONDecodeError:
                seasons = []
            for s in seasons:
                by_season[str(s)] = by_season.get(str(s), 0) + 1
        member_name = members.get(g.member_id, "未指定") if g.member_id else "未指定"
        by_member[member_name] = by_member.get(member_name, 0) + 1
        if not g.recognition_confirmed:
            unconfirmed += 1

    total = db.scalar(select(func.count()).select_from(Garment)) or 0
    return StatsOut(
        total_garments=total,
        by_category=by_category,
        by_season=by_season,
        by_color=by_color,
        by_member=by_member,
        unconfirmed_count=unconfirmed,
    )
