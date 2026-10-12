"""Proposed values are saved through the normal Admin API, not an Orion apply API."""
from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.api.endpoints.admin.site_config import put_admin_site_config
from app.db import Base
from app.models import SiteConfig
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigUpdate,
    SiteIdentity,
    SiteSeoDefaults,
    SiteTheme,
    SiteThemeButtonColors,
    SiteThemeColors,
    SiteThemeFonts,
    SiteThemeFooterColors,
    SiteThemeHeaderColors,
    SiteThemeLayout,
    SiteThemePageColors,
    SiteThemeRadius,
)
from app.services.site_config.queries import get_site_config


def test_admin_save_persists_reviewed_grouped_site_config() -> None:
    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            # The UI submits grouped fields after reviewing/editing an Orion draft.
            payload = SiteConfigUpdate(
                identity=SiteIdentity(site_name="Northline Electric", logo_path=None, logo_alt_text="Northline mark"),
                brand=SiteBrand(site_name_font="Montserrat Display, system-ui, sans-serif"),
                theme=SiteTheme(
                    preset_key="dark",
                    fonts=SiteThemeFonts(primary="Inter, system-ui, sans-serif", brand="Montserrat Display, system-ui, sans-serif", nav="Montserrat, system-ui, sans-serif"),
                    colors=SiteThemeColors(
                        page=SiteThemePageColors(bg="#0f172a", panel="#111827", text="#f8fafc", text_muted="#cbd5e1", border="#b45309"),
                        header=SiteThemeHeaderColors(bg="#020617", text="#f8fafc", border="#92400e"),
                        footer=SiteThemeFooterColors(bg="#111827", text="#e2e8f0", border="#b45309"),
                        button=SiteThemeButtonColors(bg="#1d4ed8", bg_hover="#1e40af", text="#ffffff", text_hover="#ffffff"),
                    ),
                    layout=SiteThemeLayout(container_width="1280px", content_width="780px"),
                    radius=SiteThemeRadius(card="12px", button="999px", input="6px"),
                ),
                seo_defaults=SiteSeoDefaults(title="Northline Electric", description="Electrical services."),
            )
            assert db.get(SiteConfig, 1) is None
            response = put_admin_site_config(payload, None, db)
            assert response.ok and response.meta.action == "update"
            assert response.data is not None
            saved = get_site_config(db)
            assert saved == response.data
            assert saved.identity == payload.identity
            assert saved.theme.fonts == payload.theme.fonts
            assert saved.theme.preset_key == "dark"
            assert saved.theme.colors is not None and payload.theme.colors is not None
            for surface in ("page", "header", "footer", "button"):
                assert getattr(saved.theme.colors, surface) == getattr(payload.theme.colors, surface)
            assert saved.theme.layout == payload.theme.layout
            assert saved.theme.radius == payload.theme.radius
            assert saved.seo_defaults == payload.seo_defaults
    finally:
        engine.dispose()


def test_admin_save_allows_optional_typography_fonts_to_clear() -> None:
    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            initial = SiteConfigUpdate(
                identity=SiteIdentity(site_name="Hello World"),
                brand=SiteBrand(site_name_font="Playfair Display, system-ui, sans-serif"),
                theme=SiteTheme(fonts=SiteThemeFonts(primary="Inter, system-ui, sans-serif", brand="Playfair Display, system-ui, sans-serif", nav="Montserrat, system-ui, sans-serif")),
            )
            put_admin_site_config(initial, None, db)
            # Null is an explicit user choice; it must not be replaced by old fonts.
            updated = SiteConfigUpdate(
                identity=initial.identity,
                brand=SiteBrand(site_name_font=None),
                theme=SiteTheme(fonts=SiteThemeFonts(primary="Inter, system-ui, sans-serif", brand=None, nav=None)),
            )
            response = put_admin_site_config(updated, None, db)
            assert response.data is not None
            saved = get_site_config(db)
            assert saved == response.data
            assert saved.theme.fonts is not None
            assert saved.theme.fonts.primary == "Inter, system-ui, sans-serif"
            assert saved.theme.fonts.brand is None
            assert saved.theme.fonts.nav is None
            assert saved.brand.site_name_font is None
    finally:
        engine.dispose()
