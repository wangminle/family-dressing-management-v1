import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.common import ApiResponse
from app.schemas.garment import IntakeOut, IntakeRequest
from app.services.intake import IntakeInput, IntakeResult, intake_garment
from app.utils.db_errors import ConflictError
from app.utils.serializers import garment_to_out

router = APIRouter(prefix="/garments", tags=["garments"])


def _build_intake_response(result: IntakeResult) -> IntakeOut:
    return IntakeOut(
        action=result.action,
        garment=garment_to_out(result.garment),
        message=result.message,
        needs_confirmation=result.needs_confirmation,
        job_id=result.job_id,
    )


@router.post("/intake", response_model=ApiResponse)
async def intake(
    response: Response,
    url: str | None = Form(default=None),
    name: str | None = Form(default=None),
    member_id: int | None = Form(default=None),
    member_name: str | None = Form(default=None),
    category: str | None = Form(default=None),
    sub_category: str | None = Form(default=None),
    hint_season: str | None = Form(default=None),
    hint_color: str | None = Form(default=None),
    brand: str | None = Form(default=None),
    notes: str | None = Form(default=None),
    channel: str | None = Form(default=None),
    image: UploadFile | None = File(default=None),
    db: Session = Depends(get_db),
) -> ApiResponse:
    image_path: Path | None = None
    temp_file: Path | None = None

    try:
        if image and image.filename:
            suffix = Path(image.filename).suffix or ".jpg"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                temp_file = Path(tmp.name)
                tmp.write(await image.read())
            image_path = temp_file

        result = intake_garment(
            db,
            IntakeInput(
                image_path=image_path,
                url=url,
                name=name,
                member_id=member_id,
                member_name=member_name,
                category=category,
                sub_category=sub_category,
                hint_season=hint_season,
                hint_color=hint_color,
                brand=brand,
                notes=notes,
                channel=channel,
            ),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    finally:
        if temp_file and temp_file.exists():
            temp_file.unlink(missing_ok=True)

    response.status_code = 201
    return ApiResponse(data=_build_intake_response(result).model_dump())


@router.post("/intake/json", response_model=ApiResponse)
def intake_json(payload: IntakeRequest, response: Response, db: Session = Depends(get_db)) -> ApiResponse:
    try:
        result = intake_garment(
            db,
            IntakeInput(
                url=payload.url,
                name=payload.name,
                member_id=payload.member_id,
                member_name=payload.member_name,
                category=payload.category,
                sub_category=payload.sub_category,
                hint_season=payload.hint_season,
                hint_color=payload.hint_color,
                brand=payload.brand,
                notes=payload.notes,
                channel=payload.channel,
            ),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    response.status_code = 201
    return ApiResponse(data=_build_intake_response(result).model_dump())
