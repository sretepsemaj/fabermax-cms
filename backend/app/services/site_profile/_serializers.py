from __future__ import annotations

from typing import Any

from app.models import SiteProfile
from app.schemas.site_profile import (
    AssetVocabulary,
    DefaultPageDefinition,
    SetupQuestion,
    SiteLocalization,
    SiteProfileRead,
)


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _default_pages(value: Any) -> list[DefaultPageDefinition]:
    pages: list[DefaultPageDefinition] = []
    for item in _as_list(value):
        if not isinstance(item, dict):
            continue
        try:
            pages.append(DefaultPageDefinition(**item))
        except Exception:
            continue
    return pages


def _setup_questions(value: Any) -> list[SetupQuestion]:
    questions: list[SetupQuestion] = []
    for item in _as_list(value):
        if not isinstance(item, dict):
            continue
        try:
            questions.append(SetupQuestion(**item))
        except Exception:
            continue
    return questions


def serialize_site_profile(row: SiteProfile) -> SiteProfileRead:
    return SiteProfileRead(
        id=row.id,
        profile_key=row.profile_key,
        profile_version=row.profile_version,
        label=row.label,
        description=row.description,
        status=row.status,
        is_active=bool(row.is_active),
        asset_vocabulary=AssetVocabulary(**_as_dict(row.asset_vocabulary_json)),
        localization=SiteLocalization(**_as_dict(row.localization_json)),
        enabled_templates=[str(item) for item in _as_list(row.enabled_templates_json)],
        default_pages=_default_pages(row.default_pages_json),
        template_defaults=_as_dict(row.template_defaults_json),
        setup_questions=_setup_questions(row.setup_questions_json),
        agent_notes=row.agent_notes or "",
        metadata=_as_dict(row.metadata_json),
        created_at=row.created_at,
        updated_at=row.updated_at,
    )
