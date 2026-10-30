"""Ask Orion as the page editor asks it: operators only for now, nothing saved."""
from __future__ import annotations

from dataclasses import asdict

from sqlalchemy.orm import Session

from app.schemas.orion.interpreter import PageAskData, PageAskRequest

from .context import PageRequest
from .errors import operator_only
from .service import ask_about_page


def ask_about_page_for_admin(db: Session, payload: PageAskRequest, *, is_operator: bool) -> PageAskData:
    if not is_operator:
        raise operator_only()
    answer = ask_about_page(db, PageRequest(
        request=payload.request, title=payload.title, path=payload.path, sections=payload.sections,
    ))
    data = asdict(answer)
    data.pop("model")
    return PageAskData.model_validate(data)
