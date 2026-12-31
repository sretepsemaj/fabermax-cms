from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Media, SiteConfig
from app.schemas.site_config import SiteConfigRead, SiteConfigReplace, SiteConfigUpdate
from app.services.site_config._defaults import default_site_config
from app.services.site_config._serializers import (
    normalize_theme_payload,
    serialize_site_config,
)
from app.services.site_config.fonts import check_changed_fonts
from app.services.site_config.palette import check_palette
from app.services.sites.context import active_site_id


def _merge_patch(current: dict, patch: dict) -> dict:
    next_value = dict(current)
    for key, value in patch.items():
        if (
            isinstance(value, dict)
            and isinstance(next_value.get(key), dict)
        ):
            next_value[key] = _merge_patch(next_value[key], value)
        else:
            next_value[key] = value
    return next_value


def logo_media_resolver(db: Session):
    def resolve(file_key: str) -> dict | None:
        row = db.execute(
            select(Media).where(
                Media.site_id == active_site_id(db),
                Media.file_key == str(file_key).strip(),
                Media.is_deleted.is_(False),
            )
        ).scalar_one_or_none()
        if row is None:
            return None
        return {
            "file_path": row.file_path,
            "thumb_path": row.thumb_path,
        }

    return resolve


def _check_sent_palette(theme: dict) -> None:
    # Only a palette that was sent is checked: a stored one passed when it was saved.
    palette = (theme.get("colors") or {}).get("palette")
    if isinstance(palette, dict):
        check_palette(palette)


def create_default_site_config_row(db: Session, *, commit: bool = True) -> SiteConfig:
    defaults = default_site_config()
    row = SiteConfig(
        site_id=active_site_id(db),
        identity_json=defaults["identity"],
        theme_json=defaults["theme"],
        seo_defaults_json=defaults["seo_defaults"],
    )
    db.add(row)
    db.commit() if commit else db.flush()
    db.refresh(row)
    return row


def ensure_site_config_row(db: Session, *, commit: bool = True) -> SiteConfig:
    row = db.execute(
        select(SiteConfig).where(SiteConfig.site_id == active_site_id(db))
    ).scalar_one_or_none()
    if row is not None:
        return row

    return create_default_site_config_row(db, commit=commit)


def replace_site_config(
    db: Session,
    payload: SiteConfigReplace,
) -> SiteConfigRead:
    row = ensure_site_config_row(db)
    defaults = default_site_config()

    check_changed_fonts(payload.theme.model_dump(exclude_unset=True), row.theme_json or {})
    _check_sent_palette(payload.theme.model_dump())
    identity = payload.identity.model_dump()
    if "look" not in payload.identity.model_fields_set:
        identity["look"] = "own" if (row.identity_json or {}).get("look") == "own" else "picture_first"
    row.identity_json = identity
    theme = payload.theme.model_dump()
    if "story_words_colors" not in payload.theme.model_fields_set and "story_words_colors" in (row.theme_json or {}):
        theme["story_words_colors"] = row.theme_json["story_words_colors"]
    if "fonts" not in payload.theme.model_fields_set:
        theme["fonts"] = (row.theme_json or {}).get("fonts")
    elif payload.theme.fonts is not None:
        theme["fonts"] = _merge_patch((row.theme_json or {}).get("fonts") or {}, payload.theme.fonts.model_dump(exclude_unset=True))
    sent = payload.theme.model_dump(exclude_unset=True)
    # The admin edits fonts and palette only. Merge these against the raw tenant
    # record: the read projection fills defaults and derives page/button colours,
    # neither of which belongs in an unrelated write.
    if sent.keys() <= {"fonts", "colors"} and (sent.get("colors") or {}).keys() <= {"palette"}:
        row.theme_json = _merge_patch(row.theme_json or {}, sent)
    else:
        row.theme_json = normalize_theme_payload(theme, defaults_theme=defaults["theme"])
    row.seo_defaults_json = payload.seo_defaults.model_dump()

    db.commit()
    db.refresh(row)

    return serialize_site_config(row, logo_media_resolver=logo_media_resolver(db))


def update_site_config(
    db: Session,
    payload: SiteConfigUpdate,
    *,
    commit: bool = True,
    normalize_theme: bool = True,
) -> SiteConfigRead:
    row = ensure_site_config_row(db, commit=commit)
    defaults = default_site_config()

    if payload.theme is not None:
        check_changed_fonts(payload.theme.model_dump(exclude_unset=True), row.theme_json or {})
    # A page design value stored before DES-ONE-5 is dropped on the next save.
    row.identity_json = {
        **{k: v for k, v in (row.identity_json or {}).items() if k != "page_design"},
        **(payload.identity.model_dump(exclude_unset=True) if payload.identity else {}),
    }
    if payload.theme is not None:
        row.theme_json = _merge_patch(
            dict(row.theme_json or {}),
            payload.theme.model_dump(exclude_unset=True),
        )
        if payload.theme.colors is not None and "palette" in payload.theme.colors.model_fields_set:
            _check_sent_palette(row.theme_json)
    if payload.seo_defaults is not None:
        row.seo_defaults_json = _merge_patch(
            dict(row.seo_defaults_json or {}),
            payload.seo_defaults.model_dump(exclude_unset=True),
        )

    # Presentation-only import patches must preserve unrelated historical fields.
    # Supplied fonts/palette still pass the same validators above.
    dots_only = payload.theme is not None and payload.theme.model_fields_set == {"story_words_colors"}
    if normalize_theme and not dots_only:
        row.theme_json = normalize_theme_payload(
            dict(row.theme_json or {}),
            defaults_theme=defaults["theme"],
        )

    db.commit() if commit else db.flush()
    db.refresh(row)

    return serialize_site_config(row, logo_media_resolver=logo_media_resolver(db))
