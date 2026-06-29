from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.common import ApiResponse
from app.services.stats import compute_stats
from app.services.tag_vocab import list_vocab

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=ApiResponse)
def stats(db: Session = Depends(get_db)) -> ApiResponse:
    return ApiResponse(data=compute_stats(db).model_dump())


@router.get("/tags/vocab", response_model=ApiResponse)
def tag_vocab(
    dimension: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ApiResponse:
    rows = list_vocab(db, dimension=dimension)
    return ApiResponse(
        data=[
            {
                "id": row.id,
                "dimension": row.dimension,
                "value": row.value,
                "label_zh": row.label_zh,
                "sort_order": row.sort_order,
            }
            for row in rows
        ]
    )
