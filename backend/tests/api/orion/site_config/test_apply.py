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
    SiteThemeColors,
    SiteThemeLayout,
    SiteThemeRadius,
)
from app.services.orion.site_config.apply import apply_site_config_proposal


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
            primary_font='Georgia, serif',
            colors=SiteThemeColors(bg='#ffffff', panel='#f8fafc', text='#111827'),
            layout=SiteThemeLayout(container_width='960px', content_width='680px'),
            radius=SiteThemeRadius(card='8px', button='8px', input='6px'),
        ),
        seo_defaults=SiteSeoDefaults(title='Old SEO', description='Old description'),
    )

    summary = OrionSiteSummary(
        site_name='Northline Electric',
        logo_preference='no_logo',
        site_name_font='Montserrat Display',
        primary_font='Inter',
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
        site_name_font='Montserrat Display',
        logo_path=None,
        primary_font='Inter, system-ui, sans-serif',
        theme=SiteTheme(
            preset_key='dark',
            primary_font='Inter, system-ui, sans-serif',
            colors=SiteThemeColors(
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
        patch('app.services.orion.site_config.apply.get_site_config', return_value=current),
        patch('app.services.orion.site_config.apply.update_site_config', return_value=current) as update_mock,
    ):
        apply_site_config_proposal(db, proposal)

    _, payload = update_mock.call_args.args
    assert payload.identity.site_name == 'Northline Electric'
    assert payload.identity.logo_path is None
    assert payload.brand.site_name_font == 'Montserrat Display'
    assert payload.theme.preset_key == 'dark'
    assert payload.theme.primary_font == 'Inter, system-ui, sans-serif'
    assert payload.theme.layout.container_width == '1280px'
    assert payload.theme.radius.button == '999px'
    assert payload.seo_defaults.title == 'Northline Electric'
    assert payload.seo_defaults.description == 'Electrical services for homes and businesses.'
