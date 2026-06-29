from pydantic import BaseModel


class StatsOut(BaseModel):
    total_garments: int
    by_category: dict[str, int]
    by_season: dict[str, int]
    by_color: dict[str, int]
    by_member: dict[str, int]
    unconfirmed_count: int
