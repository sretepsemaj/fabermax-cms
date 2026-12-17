"""Read-only look preparation and validated, presentation-only application."""
from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.design_families.gallery_atelier import GALLERY_ATELIER
from app.models import Media, Site, SiteConfig
from app.models.header_nav import HeaderNavSettings
from app.schemas.header_nav import HeaderNavReplace
from app.schemas.site_config import SiteConfigUpdate
from app.services.header_nav.commands import replace_header_nav
from app.services.site_config._serializers import serialize_site_config
from app.services.site_config.commands import (
    _merge_patch,
    logo_media_resolver,
    update_site_config,
)
from app.services.site_config.fonts import check_changed_fonts
from app.services.site_config.palette import check_palette
from app.services.site_import.colors.palette import palette_from_old_site
from app.services.site_import.colors.read import read_old_site_styles
from app.services.site_import.colors.roles import colors_by_role
from app.services.site_import.fetch import Fetcher, ImportFetchError
from app.services.site_import.look_read import font_choice, read_roles
from app.services.sites.context import active_site_id


@dataclass
class ProposedLook:
    settings: SiteConfigUpdate
    header: HeaderNavReplace
    report: dict

    def snapshot(self, db: Session) -> dict:
        cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == active_site_id(db)))
        assert cfg is not None
        patch = self.settings.model_dump(exclude_unset=True)
        proposed = SiteConfig(identity_json=_merge_patch(cfg.identity_json or {}, patch.get("identity", {})),
                              theme_json=_merge_patch(cfg.theme_json or {}, patch.get("theme", {})),
                              seo_defaults_json=cfg.seo_defaults_json, id=cfg.id, site_id=cfg.site_id,
                              updated_at=cfg.updated_at)
        site_config = serialize_site_config(proposed, logo_media_resolver=logo_media_resolver(db)).model_dump(mode="json")
        # The import checks the exact stored palette, not read-only derived fields.
        palette = patch.get("theme", {}).get("colors", {}).get("palette")
        if palette:
            site_config["theme"]["colors"]["palette"] = palette
        return {"site_config": site_config, "header_nav": self.header.model_dump(mode="json")}

    def apply(self, db: Session) -> None:
        # Both payloads were validated before any writes; one settings transaction.
        update_site_config(db, self.settings, commit=False, normalize_theme=False)
        replace_header_nav(db, self.header, commit=False)
        db.commit()

    def save_report(self, workspace: Path, *, applied: bool = False) -> None:
        self.report["mode"] = "applied" if applied else "proposed, not yet applied"
        (workspace / "look-report.json").write_text(json.dumps(self.report, indent=2) + "\n", encoding="utf-8")

    def lines(self) -> list[str]:
        return ["", "Old site look (found -> proposed; not yet applied):", *[
            f"  {item['item']}: {json.dumps(item['found'], ensure_ascii=False)} -> {json.dumps(item['set'], ensure_ascii=False)}"
            + (f" — {item['reason']}" if item.get("reason") else "") for item in self.report["items"]]]


def prepare_look(db: Session, base: str, page_fetcher: Fetcher, style_fetcher: Fetcher | Callable[[], Fetcher], *, required: bool = False) -> ProposedLook:
    cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == active_site_id(db)))
    if cfg is None:
        raise ValueError("Existing Picture First settings are required")
    row = db.scalar(select(HeaderNavSettings).where(HeaderNavSettings.site_id == active_site_id(db)))
    header = HeaderNavReplace.model_validate({key: getattr(row, key) for key in HeaderNavReplace.model_fields} if row else {})
    items: list[dict] = []
    def record(item, found, value, reason=""):
        items.append({"item": item, "found": found, "set": value, **({"reason": reason} if reason else {})})
    try:
        home, css, theme_color, notes = read_old_site_styles(base, page_fetcher, style_fetcher, required=required)
    except ImportFetchError as exc:
        if required:
            raise
        home, css, theme_color, notes = "", "", None, [str(exc)]
    for note in notes:
        record("source acquisition", None, None, note)
    found_colors = colors_by_role(css, theme_color=theme_color)
    palette = palette_from_old_site(found_colors, GALLERY_ATELIER)
    raw = read_roles(home, css, base)
    theme: dict = {}
    identity: dict = {"look": "own"}
    record("look", (cfg.identity_json or {}).get("look"), "own")
    if palette:
        theme["colors"] = {"palette": palette}
    record("colours", found_colors or None, palette or (cfg.theme_json or {}).get("colors", {}).get("palette"),
           "Existing palette builder: readable seven-colour approximation; absent roles use its gallery-family fallback" if palette else "No reliable old colours; existing palette retained")
    palette_value = palette or (cfg.theme_json or {}).get("colors", {}).get("palette") or {}
    for role, slot in {"background": "background", "text": "text", "heading": "text", "link": "accent",
                       "link_hover": "accent", "button": "brand", "footer": "dark"}.items():
        record("colour." + role, found_colors.get(role), palette_value.get(slot),
               "Mapped by the existing seven-colour palette builder" if role in found_colors else "Role absent; existing palette-builder fallback, not an observed colour")
    fonts = {}
    for role, finding in raw["fonts"].items():
        value, reason = finding["found"], finding["reason"]
        if value:
            fonts[role], replacement = font_choice(value)
            reason = "; ".join(filter(None, [reason, replacement]))
        else:
            existing_fonts = (cfg.theme_json or {}).get("fonts") or {}
            existing = existing_fonts.get(role) or existing_fonts.get("primary")
            fonts[role] = font_choice(existing)[0] if existing else "system-sans"
            reason += "; retained catalogue choice or safe system-sans default"
        record("font." + role, value, fonts[role], reason)
    theme["fonts"] = fonts
    name, reason = raw["title"], raw["title_reason"]
    if not name and raw["page_title"]:
        name, reason = raw["page_title"], reason + "; used the page title"
    if not name:
        store = (cfg.identity_json or {}).get("site_name") or db.scalar(select(Site.name).where(Site.id == cfg.site_id))
        name, reason = store or base, reason + ("; used the store name" if store else "; used the source address")
    identity["site_name"] = name
    record("title", name, name, reason)
    logo = raw["logo"]
    logo_reason = "Header branding absent; existing logo retained"
    if logo:
        # Match only known local references, never guess by basename or fetch logo bytes.
        path = urlsplit(logo["url"]).path
        match = next((media for media in db.scalars(select(Media).where(Media.site_id == active_site_id(db), Media.is_deleted.is_(False)))
                      if logo["url"] == media.file_path or (urlsplit(logo["url"]).netloc == urlsplit(base).netloc
                          and path == media.file_path and path.startswith("/media/"))), None)
        if match:
            identity.update(logo_media_key=match.file_key, logo_alt_text=logo["alt"])
            logo_reason = "Matched existing site media"
        else:
            logo_reason = "Unmatched source logo; media library and existing logo retained"
    elif raw["title"]:
        identity.update(logo_media_key=None, logo_alt_text=None)
        logo_reason = "No logo in the old header"
    record("logo", logo, identity.get("logo_media_key", (cfg.identity_json or {}).get("logo_media_key")), logo_reason)
    roles = raw["roles"]
    header_values = header.model_dump()
    def choice(field, value, result, reason=""):
        if result is not None:
            header_values[field] = result
        record("header." + field, value or None, header_values[field], reason or ("No reliable rule; existing/default setting retained" if result is None else ""))
    align = roles["header"].get("text-align") or roles["brand"].get("text-align")
    direction = roles["header"].get("flex-direction")
    layout = "logo-site-center-links-below-center" if align == "center" or direction == "column" else "logo-site-inline-split" if align == "left" or roles["header"].get("justify-content") == "space-between" else None
    choice("layout_preset", {"align": align, "direction": direction}, layout,
           "Mapped observed header arrangement to existing preset" if layout else "Header arrangement not reliable; existing/default retained")
    for role in ("brand", "nav"):
        for css_key, field in (("letter-spacing", "letter_spacing"), ("font-size", "font_size"), ("font-weight", "font_weight")):
            value = roles[role].get(css_key)
            result = None
            if value:
                number = re.fullmatch(r"(-?[\d.]+)(px|em|rem)?", value)
                if css_key == "letter-spacing" and value == "normal":
                    result = "normal"
                elif css_key == "font-weight" and value in {"normal", "bold"}:
                    result = value
                elif number:
                    amount = float(number[1])
                    if css_key == "letter-spacing":
                        result = "narrow" if amount < 0 else "normal" if amount == 0 else "wide"
                    elif css_key == "font-weight":
                        result = min({400: "normal", 500: "medium", 600: "semibold", 700: "bold"}.items(), key=lambda pair: abs(pair[0] - amount))[1]
                    else:
                        amount *= 16 if number[2] in {"em", "rem"} else 1
                        sizes = {16: "sm", 20: "md", 26: "lg", 32: "xl"} if role == "brand" else {12: "sm", 14: "md", 16: "lg"}
                        result = min(sizes.items(), key=lambda pair: abs(pair[0] - amount))[1]
            choice(role + "_" + field, value, result, "Approximation to existing discrete setting (em/rem assumes 16px)" if result and value != result else "")
    transform = roles["nav"].get("text-transform")
    choice("nav_text_transform", transform, transform if transform in {"none", "uppercase"} else None,
           "Unsupported case rule; existing choice retained" if transform and transform not in {"none", "uppercase"} else "")
    record("header.title_case", roles["brand"].get("text-transform"), identity.get("site_name", (cfg.identity_json or {}).get("site_name")),
           "Site name keeps its exact visible text case; no title-transform setting exists")
    gap = roles["nav"].get("gap") or roles["nav"].get("column-gap")
    gap_match = re.fullmatch(r"([\d.]+)(px|em|rem)?", gap or "")
    spacing = None
    if gap_match:
        pixels = float(gap_match[1]) * (16 if gap_match[2] in {"em", "rem"} else 1)
        spacing = min({12: "tight", 20: "normal", 32: "wide"}.items(), key=lambda pair: abs(pair[0] - pixels))[1]
    choice("link_spacing", gap, spacing, "Approximation to nearest existing link gap" if spacing else "")
    check_changed_fonts(theme, cfg.theme_json or {})
    if palette:
        check_palette(palette)
    return ProposedLook(SiteConfigUpdate.model_validate({"identity": identity, "theme": theme}),
                        HeaderNavReplace.model_validate(header_values), {"items": items, "source": base})
