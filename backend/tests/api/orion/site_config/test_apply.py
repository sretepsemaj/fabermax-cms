from __future__ import annotations

from datetime import UTC, datetime
from typing import cast
from unittest.mock import patch

from sqlalchemy.orm import Session

from app.schemas.orion.site_config import OrionSiteProposal, OrionSiteSummary
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigRead,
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
from app.services.orion.site_config.setup.save_put import apply_site_config_proposal


def test_apply_site_config_proposal_uses_direct_proposal_shape() -> None:
    current = SiteConfigRead(
        id=1,
        updated_at=datetime.now(UTC),
        identity=SiteIdentity(
            site_name='Old Name',
            logo_path='/old-logo.svg',
            logo_alt_text='Old Name',
        ),
        brand=SiteBrand(site_name_font='Playfair Display'),
        theme=SiteTheme(
            preset_key='light',
            fonts=SiteThemeFonts(
                primary='Georgia, serif',
                brand='Playfair Display',
                nav='Georgia, serif',
            ),
            primary_font='Georgia, serif',
            colors=SiteThemeColors(
                page=SiteThemePageColors(bg='#ffffff', panel='#f8fafc', text='#111827', text_muted='#475569', border='#e2e8f0'),
                header=SiteThemeHeaderColors(bg='#ffffff', text='#111827', border='#e2e8f0'),
                footer=SiteThemeFooterColors(bg='#e2e8f0', text='#111827', border='#cbd5e1'),
                button=SiteThemeButtonColors(bg='#2563eb', bg_hover='#1d4ed8', text='#ffffff', text_hover='#ffffff'),
                bg='#ffffff',
                panel='#f8fafc',
                text='#111827',
                text_muted='#475569',
                border='#e2e8f0',
                border_soft='#cbd5e1',
                button_bg='#2563eb',
                button_bg_hover='#1d4ed8',
                button_text='#ffffff',
                button_text_hover='#ffffff',
            ),
            layout=SiteThemeLayout(container_width='960px', content_width='680px'),
            radius=SiteThemeRadius(card='8px', button='8px', input='6px'),
        ),
        seo_defaults=SiteSeoDefaults(title='Old SEO', description='Old description'),
    )

    summary = OrionSiteSummary(
        site_name='Northline Electric',
        logo_preference='no_logo',
        logo_alt_text='Northline Electric mark',
        brand_font='Montserrat Display',
        primary_font='Inter',
        nav_font='Montserrat',
        primary_color='blue',
        accent_color='gold',
        theme_mode='dark',
        container_width='1280px',
        content_width='780px',
        card_radius='12px',
        button_radius='999px',
        input_radius='6px',
        seo_title='Northline Electric',
        seo_description='Electrical services for homes and businesses.',
    )

    proposal = OrionSiteProposal(
        site_name='Northline Electric',
        logo_alt_text='Northline Electric mark',
        site_name_font='Montserrat Display, system-ui, sans-serif',
        logo_path=None,
        primary_font='Inter, system-ui, sans-serif',
        nav_font='Montserrat, system-ui, sans-serif',
        theme=SiteTheme(
            preset_key='dark',
            fonts=SiteThemeFonts(
                primary='Inter, system-ui, sans-serif',
                brand='Montserrat Display, system-ui, sans-serif',
                nav='Montserrat, system-ui, sans-serif',
            ),
            primary_font='Inter, system-ui, sans-serif',
            colors=SiteThemeColors(
                page=SiteThemePageColors(
                    bg='#0f172a',
                    panel='#111827',
                    text='#f8fafc',
                    text_muted='#cbd5e1',
                    border='#b45309',
                ),
                header=SiteThemeHeaderColors(
                    bg='#020617',
                    text='#f8fafc',
                    border='#92400e',
                ),
                footer=SiteThemeFooterColors(
                    bg='#111827',
                    text='#e2e8f0',
                    border='#b45309',
                ),
                button=SiteThemeButtonColors(
                    bg='#1d4ed8',
                    bg_hover='#1e40af',
                    text='#ffffff',
                    text_hover='#ffffff',
                ),
                bg='#0f172a',
                panel='#111827',
                text='#f8fafc',
                text_muted='#cbd5e1',
                border='#b45309',
                border_soft='#92400e',
                button_bg='#1d4ed8',
                button_bg_hover='#1e40af',
                button_text='#ffffff',
                button_text_hover='#ffffff',
            ),
            layout=SiteThemeLayout(container_width='1280px', content_width='780px'),
            radius=SiteThemeRadius(card='12px', button='999px', input='6px'),
        ),
        default_seo_title='Northline Electric',
        default_seo_description='Electrical services for homes and businesses.',
        agent_notes='Use these defaults across the site shell.',
        apply_mode='put',
        metadata={'orion_summary': summary.model_dump(mode='python')},
    )

    db = cast(Session, object())

    with (
        patch('app.services.orion.site_config.setup.save_put.get_site_config', return_value=current),
        patch('app.services.orion.site_config.setup.save_put.update_site_config', return_value=current) as update_mock,
    ):
        apply_site_config_proposal(db, proposal)

    _, payload = update_mock.call_args.args
    assert payload.identity.site_name == 'Northline Electric'
    assert payload.identity.logo_path is None
    assert payload.identity.logo_alt_text == 'Northline Electric mark'
    dumped_brand = payload.brand.model_dump(mode='python')
    assert dumped_brand['site_name_font'] == 'Montserrat Display, system-ui, sans-serif'
    assert payload.theme.preset_key == 'dark'
    assert payload.theme.fonts is not None
    assert payload.theme.fonts.primary == 'Inter, system-ui, sans-serif'
    assert payload.theme.fonts.brand == 'Montserrat Display, system-ui, sans-serif'
    assert payload.theme.fonts.nav == 'Montserrat, system-ui, sans-serif'
    dumped_theme = payload.theme.model_dump(mode='python')
    assert dumped_theme['primary_font'] == 'Inter, system-ui, sans-serif'
    assert payload.theme.colors is not None
    assert payload.theme.colors.page is not None
    assert payload.theme.colors.page.bg == '#0f172a'
    assert payload.theme.colors.header is not None
    assert payload.theme.colors.header.bg == '#020617'
    assert payload.theme.colors.footer is not None
    assert payload.theme.colors.footer.bg == '#111827'
    assert payload.theme.colors.button is not None
    assert payload.theme.colors.button.bg == '#1d4ed8'
    assert payload.theme.layout.container_width == '1280px'
    assert payload.theme.radius.button == '999px'
    assert payload.seo_defaults.title == 'Northline Electric'
    assert payload.seo_defaults.description == 'Electrical services for homes and businesses.'


def test_apply_site_config_proposal_allows_optional_typography_fonts_to_clear() -> None:
    current = SiteConfigRead(
        id=1,
        updated_at=datetime.now(UTC),
        identity=SiteIdentity(
            site_name='Hello World',
            logo_path=None,
            logo_alt_text='Hello World',
        ),
        brand=SiteBrand(site_name_font='Playfair Display, system-ui, sans-serif'),
        theme=SiteTheme(
            preset_key='light',
            fonts=SiteThemeFonts(
                primary='Inter, system-ui, sans-serif',
                brand='Playfair Display, system-ui, sans-serif',
                nav='Montserrat, system-ui, sans-serif',
            ),
            primary_font='Inter, system-ui, sans-serif',
            colors=SiteThemeColors(
                page=SiteThemePageColors(bg='#ffffff', panel='#f8fafc', text='#111827', text_muted='#475569', border='#e2e8f0'),
                header=SiteThemeHeaderColors(bg='#ffffff', text='#111827', border='#e2e8f0'),
                footer=SiteThemeFooterColors(bg='#e2e8f0', text='#111827', border='#cbd5e1'),
                button=SiteThemeButtonColors(bg='#2563eb', bg_hover='#1d4ed8', text='#ffffff', text_hover='#ffffff'),
                bg='#ffffff',
                panel='#f8fafc',
                text='#111827',
                text_muted='#475569',
                border='#e2e8f0',
                border_soft='#cbd5e1',
                button_bg='#2563eb',
                button_bg_hover='#1d4ed8',
                button_text='#ffffff',
                button_text_hover='#ffffff',
            ),
            layout=SiteThemeLayout(container_width='960px', content_width='680px'),
            radius=SiteThemeRadius(card='8px', button='8px', input='6px'),
        ),
        seo_defaults=SiteSeoDefaults(title=None, description=None),
    )

    summary = OrionSiteSummary(
        primary_font='Inter',
        brand_font='',
        nav_font='',
    )

    proposal = OrionSiteProposal(
        site_name='Hello World',
        logo_alt_text='Hello World',
        site_name_font=None,
        logo_path=None,
        primary_font='Inter, system-ui, sans-serif',
        nav_font=None,
        theme=SiteTheme(
            preset_key='light',
            fonts=SiteThemeFonts(
                primary='Inter, system-ui, sans-serif',
                brand=None,
                nav=None,
            ),
            primary_font='Inter, system-ui, sans-serif',
            colors=current.theme.colors,
            layout=current.theme.layout,
            radius=current.theme.radius,
        ),
        default_seo_title=None,
        default_seo_description=None,
        agent_notes='Use these defaults across the site shell.',
        apply_mode='put',
        metadata={'orion_summary': summary.model_dump(mode='python')},
    )

    db = cast(Session, object())

    with (
        patch('app.services.orion.site_config.setup.save_put.get_site_config', return_value=current),
        patch('app.services.orion.site_config.setup.save_put.update_site_config', return_value=current) as update_mock,
    ):
        apply_site_config_proposal(db, proposal)

    _, payload = update_mock.call_args.args
    assert payload.theme.fonts is not None
    assert payload.theme.fonts.primary == 'Inter, system-ui, sans-serif'
    assert payload.theme.fonts.brand is None
    assert payload.theme.fonts.nav is None
    assert payload.brand.site_name_font is None
