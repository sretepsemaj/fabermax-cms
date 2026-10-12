from __future__ import annotations

from app.schemas.orion.site_config import OrionSiteSummary
from app.services.orion.site_config.setup.proposal import (
    propose_site_config_from_summary,
)


def test_proposal_uses_explicit_owned_theme_and_component_fields() -> None:
    summary = OrionSiteSummary(
        site_name='Northline Electric',
        primary_font='Inter',
        brand_font='Playfair Display',
        nav_font='Montserrat',
        primary_color='blue',
        accent_color='gold',
        theme_mode='dark',
        container_width='1280px',
        content_width='780px',
        card_radius='10px',
        button_radius='999px',
        input_radius='6px',
        seo_title='Northline Electric',
        seo_description='Electrical services for homes and businesses.',
    )

    proposal = propose_site_config_from_summary(summary, active_card_key='theme', card_summary={})

    # Orion proposes only; persistence belongs to the normal admin save endpoint.
    assert 'apply_mode' not in proposal.model_dump()
    assert proposal.primary_font == 'Inter, system-ui, sans-serif'
    assert proposal.nav_font == 'Montserrat, system-ui, sans-serif'
    assert proposal.theme is not None
    assert proposal.theme.preset_key == 'dark'
    assert proposal.theme.fonts is not None
    assert proposal.theme.fonts.primary == 'Inter, system-ui, sans-serif'
    assert proposal.theme.fonts.brand == 'Playfair Display, system-ui, sans-serif'
    assert proposal.theme.fonts.nav == 'Montserrat, system-ui, sans-serif'
    assert proposal.theme.layout is not None
    assert proposal.theme.layout.container_width == '1280px'
    assert proposal.theme.layout.content_width == '780px'
    assert proposal.theme.radius is not None
    assert proposal.theme.radius.card == '10px'
    assert proposal.theme.radius.button == '999px'
    assert proposal.theme.radius.input == '6px'
    assert proposal.theme.colors is not None
    assert proposal.theme.colors.page is not None
    assert proposal.theme.colors.page.bg == '#0f172a'
    assert proposal.theme.colors.header is not None
    assert proposal.theme.colors.header.text == '#f8fafc'
    assert proposal.theme.colors.footer is not None
    assert proposal.theme.colors.footer.bg == '#111827'
    assert proposal.theme.colors.button is not None
    assert proposal.theme.colors.button.bg == '#1d4ed8'
    assert proposal.theme.colors.page.border == '#b45309'
    dumped_theme = proposal.theme.model_dump(mode='python')
    assert dumped_theme['primary_font'] is None
    assert dumped_theme['colors']['border'] is None


def test_proposal_keeps_brand_font_separate_from_primary_font() -> None:
    summary = OrionSiteSummary(
        site_name='Aster Studio',
        brand_font='Playfair Display',
        primary_font='Montserrat',
        primary_color='green',
        theme_mode='light',
    )

    proposal = propose_site_config_from_summary(
        summary,
        active_card_key='typography',
        card_summary={'primary_font': 'Montserrat'},
    )

    assert proposal.site_name_font == 'Playfair Display, system-ui, sans-serif'
    assert proposal.primary_font == 'Montserrat, system-ui, sans-serif'
    assert proposal.theme is not None
    assert proposal.theme.fonts is not None
    assert proposal.theme.fonts.brand == 'Playfair Display, system-ui, sans-serif'
    assert proposal.theme.fonts.primary == 'Montserrat, system-ui, sans-serif'


def test_proposal_includes_orion_summary_metadata_for_review_and_overlay() -> None:
    summary = OrionSiteSummary(
        site_name='Beacon Legal',
        primary_color='gray',
        theme_mode='light',
    )

    proposal = propose_site_config_from_summary(summary, active_card_key='theme', card_summary={'primary_color': 'gray'})

    assert proposal.metadata['active_card_key'] == 'theme'
    orion_summary = proposal.metadata['orion_summary']
    assert isinstance(orion_summary, dict)
    assert orion_summary['site_name'] == 'Beacon Legal'
    assert orion_summary['primary_color'] == 'gray'
    assert 'site_config_patch' not in proposal.metadata
