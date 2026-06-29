from __future__ import annotations

from app.schemas.garment import GarmentOut
from app.utils.json_helpers import deserialize_json_dict, deserialize_json_list


def member_bindings(raw: str | None) -> dict | None:
    return deserialize_json_dict(raw)


def member_to_out(member) -> "MemberOut":
    from app.schemas.member import MemberOut

    return MemberOut(
        id=member.id,
        name=member.name,
        role=member.role,
        avatar_path=member.avatar_path,
        channel_bindings=member_bindings(member.channel_bindings),
        created_at=member.created_at,
        updated_at=member.updated_at,
    )


def garment_to_out(garment) -> GarmentOut:
    return GarmentOut(
        id=garment.id,
        member_id=garment.member_id,
        name=garment.name,
        category=garment.category,
        sub_category=garment.sub_category,
        primary_color=garment.primary_color,
        secondary_colors=deserialize_json_list(garment.secondary_colors),
        seasons=deserialize_json_list(garment.seasons),
        occasions=deserialize_json_list(garment.occasions),
        material=garment.material,
        brand=garment.brand,
        size=garment.size,
        status=garment.status,
        source=garment.source,
        source_url=garment.source_url,
        image_path=garment.image_path,
        original_image_path=garment.original_image_path,
        thumbnail_path=garment.thumbnail_path,
        recognition_confirmed=garment.recognition_confirmed,
        recognition_status=garment.recognition_status,
        recognition_confidence=garment.recognition_confidence,
        recognition=deserialize_json_dict(garment.recognition_json),
        notes=garment.notes,
        created_at=garment.created_at,
        updated_at=garment.updated_at,
    )
