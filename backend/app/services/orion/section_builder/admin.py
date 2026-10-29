"""The section builder as the admin asks for it: operators only for now, nothing saved."""
from __future__ import annotations

from dataclasses import asdict

from sqlalchemy.orm import Session

from app.schemas.orion.section_builder import SectionBuildData, SectionBuildRequest

from .context import UnknownImage
from .errors import operator_only, unknown_image
from .request import SectionRequest
from .service import build_section


def build_section_for_admin(db: Session, payload: SectionBuildRequest, *, is_operator: bool) -> SectionBuildData:
    if not is_operator:
        raise operator_only()
    request = SectionRequest(
        request=payload.request,
        copy=payload.copy_text,
        image_paths=payload.image_paths,
        current=payload.current.model_dump() if payload.current else None,
    )
    try:
        build = build_section(db, request)
    except UnknownImage as exc:
        raise unknown_image(str(exc)) from exc
    data = asdict(build)
    data.pop("model")
    return SectionBuildData.model_validate(data)
