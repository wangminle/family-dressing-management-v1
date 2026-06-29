from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Garment
from app.schemas.common import ApiResponse
from app.schemas.garment import GarmentCreate, GarmentListOut, GarmentUpdate
from app.services.garments import delete_garment, get_garment, list_garments, update_garment
from app.services.intake import confirm_garment
from app.utils.db_errors import ConflictError, rollback_on_integrity
from app.utils.serializers import garment_to_out

router = APIRouter(prefix="/garments", tags=["garments"])


@router.get("", response_model=ApiResponse)
def list_all(
    keyword: str | None = Query(default=None),
    category: str | None = Query(default=None),
    season: str | None = Query(default=None),
    color: str | None = Query(default=None),
    member_id: int | None = Query(default=None),
    status: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> ApiResponse:
    items, total = list_garments(
        db,
        keyword=keyword,
        category=category,
        season=season,
        color=color,
        member_id=member_id,
        status=status,
        limit=limit,
        offset=offset,
    )
    return ApiResponse(data=GarmentListOut(items=[garment_to_out(g) for g in items], total=total))


@router.post("", response_model=ApiResponse, status_code=201)
def create(payload: GarmentCreate, db: Session = Depends(get_db)) -> ApiResponse:
    from app.utils.json_helpers import serialize_json_list

    garment = Garment(
        member_id=payload.member_id,
        name=payload.name.strip(),
        category=payload.category,
        sub_category=payload.sub_category,
        primary_color=payload.primary_color,
        secondary_colors=serialize_json_list(payload.secondary_colors),
        seasons=serialize_json_list(payload.seasons),
        occasions=serialize_json_list(payload.occasions),
        material=payload.material,
        brand=payload.brand,
        size=payload.size,
        status=payload.status,
        notes=payload.notes,
        source="manual",
        recognition_confirmed=True,
        recognition_status="ready",
    )
    db.add(garment)
    try:
        db.commit()
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(rollback_on_integrity(db, exc))) from exc
    db.refresh(garment)
    return ApiResponse(data=garment_to_out(garment).model_dump())


@router.get("/{garment_id}", response_model=ApiResponse)
def detail(garment_id: int, db: Session = Depends(get_db)) -> ApiResponse:
    garment = get_garment(db, garment_id)
    if not garment:
        raise HTTPException(status_code=404, detail="服装不存在")
    return ApiResponse(data=garment_to_out(garment).model_dump())


@router.patch("/{garment_id}", response_model=ApiResponse)
def patch(garment_id: int, payload: GarmentUpdate, db: Session = Depends(get_db)) -> ApiResponse:
    garment = get_garment(db, garment_id)
    if not garment:
        raise HTTPException(status_code=404, detail="服装不存在")
    updates = payload.model_dump(exclude_unset=True)
    try:
        garment = update_garment(db, garment, updates)
    except ConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse(data=garment_to_out(garment).model_dump())


@router.delete("/{garment_id}", response_model=ApiResponse)
def remove(garment_id: int, db: Session = Depends(get_db)) -> ApiResponse:
    garment = get_garment(db, garment_id)
    if not garment:
        raise HTTPException(status_code=404, detail="服装不存在")
    delete_garment(db, garment)
    return ApiResponse(data={"deleted": garment_id})


@router.post("/{garment_id}/confirm", response_model=ApiResponse)
def confirm(garment_id: int, db: Session = Depends(get_db)) -> ApiResponse:
    try:
        garment = confirm_garment(db, garment_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ApiResponse(data=garment_to_out(garment).model_dump())
