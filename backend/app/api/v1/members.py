from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.common import ApiResponse
from app.schemas.member import MemberBind, MemberCreate, MemberOut
from app.services.members import bind_member_channel, create_member, list_members
from app.utils.db_errors import ConflictError
from app.utils.serializers import member_bindings, member_to_out

router = APIRouter(prefix="/members", tags=["members"])


@router.get("", response_model=ApiResponse)
def get_members(db: Session = Depends(get_db)) -> ApiResponse:
    members = list_members(db)
    items = [member_to_out(m).model_dump() for m in members]
    return ApiResponse(data={"items": items, "total": len(items)})


@router.post("", response_model=ApiResponse, status_code=201)
def add_member(payload: MemberCreate, db: Session = Depends(get_db)) -> ApiResponse:
    member = create_member(db, payload.name, payload.role)
    return ApiResponse(data=member_to_out(member).model_dump())


@router.post("/bind", response_model=ApiResponse)
def bind_channel(payload: MemberBind, db: Session = Depends(get_db)) -> ApiResponse:
    try:
        result = bind_member_channel(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    data = member_to_out(result.member).model_dump()
    data["message"] = result.message
    return ApiResponse(data=data)
