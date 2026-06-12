from __future__ import annotations

from app.schemas.orion.site_config import OrionSiteSummary
from app.services.orion.site_config.summary_state import merge_site_config_summary


def test_merge_preserves_branding_fields_when_typography_updates() -> None:
    previous = OrionSiteSummary(
        admin_message='set branding',
        model_status='completed',
        model_input={
            'card_key': 'branding',
            'card_summary': {
                'site_name': 'Acme Electric',
                'logo_path': '/logo.svg',
                'logo_alt_text': 'Acme Electric logo',
                'missing_fields': [],
            },
        },
        site_name='Acme Electric',
        logo_preference='has_logo',
        logo_path='/logo.svg',
        logo_alt_text='Acme Electric logo',
        missing_fields=[],
    )

    next_summary = OrionSiteSummary(
        admin_message='use inter for the main font',
        model_status='completed',
        model_input={
            'card_key': 'typography',
            'card_summary': {
                'primary_font': 'Inter',
                'brand_font': 'Montserrat',
                'nav_font': 'Inter',
                'missing_fields': [],
            },
        },
        font_preference='Inter',
        primary_font='Inter',
        brand_font='Montserrat',
        nav_font='Inter',
        site_name_font='Montserrat',
        missing_fields=[],
    )

    merged = merge_site_config_summary(previous, next_summary)
    merged_dump = merged.model_dump(mode='python')

    assert merged.site_name == 'Acme Electric'
    assert merged.logo_path == '/logo.svg'
    assert merged.logo_alt_text == 'Acme Electric logo'
    assert merged_dump['site_name_font'] == 'Montserrat'
    assert merged.brand_font == 'Montserrat'
    assert merged.primary_font == 'Inter'
    assert merged.nav_font == 'Inter'



def test_merge_allows_clearing_theme_fields_on_same_card() -> None:
    previous = OrionSiteSummary(
        admin_message='blue and gold dark theme',
        model_status='completed',
        model_input={
            'card_key': 'theme',
            'card_summary': {
                'primary_color': 'blue',
                'accent_color': 'gold',
                'theme_mode': 'dark',
                'missing_fields': [],
            },
        },
        color_preferences=['blue', 'gold'],
        primary_color='blue',
        accent_color='gold',
        theme_mode='dark',
        missing_fields=[],
    )

    next_summary = OrionSiteSummary(
        admin_message='clear the accent and let it be light',
        model_status='completed',
        model_input={
            'card_key': 'theme',
            'card_summary': {
                'primary_color': 'blue',
                'accent_color': None,
                'theme_mode': 'light',
                'missing_fields': [],
            },
        },
        color_preferences=['blue'],
        primary_color='blue',
        accent_color='',
        theme_mode='light',
        missing_fields=[],
    )

    merged = merge_site_config_summary(previous, next_summary)
    merged_dump = merged.model_dump(mode='python')

    assert merged.primary_color == 'blue'
    assert merged.accent_color == ''
    assert merged.theme_mode == 'light'
    assert merged_dump['color_preferences'] == ['blue']



def test_merge_allows_clearing_component_fields_on_same_card() -> None:
    previous = OrionSiteSummary(
        admin_message='soft rounded components',
        model_status='completed',
        model_input={
            'card_key': 'components',
            'card_summary': {
                'container_width': '1120px',
                'content_width': '720px',
                'card_radius': '8px',
                'button_radius': '6px',
                'input_radius': '6px',
                'missing_fields': [],
            },
        },
        container_width='1120px',
        content_width='720px',
        card_radius='8px',
        button_radius='6px',
        input_radius='6px',
        missing_fields=[],
    )

    next_summary = OrionSiteSummary(
        admin_message='clear the widths and keep only square buttons',
        model_status='completed',
        model_input={
            'card_key': 'components',
            'card_summary': {
                'container_width': None,
                'content_width': None,
                'card_radius': None,
                'button_radius': '0px',
                'input_radius': None,
                'missing_fields': [],
            },
        },
        container_width='',
        content_width='',
        card_radius='',
        button_radius='0px',
        input_radius='',
        missing_fields=[],
    )

    merged = merge_site_config_summary(previous, next_summary)

    assert merged.container_width == ''
    assert merged.content_width == ''
    assert merged.card_radius == ''
    assert merged.button_radius == '0px'
    assert merged.input_radius == ''



def test_merge_preserves_active_card_missing_fields_even_when_empty() -> None:
    previous = OrionSiteSummary(
        admin_message='set theme',
        model_status='completed',
        model_input={
            'card_key': 'theme',
            'card_summary': {
                'primary_color': '',
                'accent_color': None,
                'theme_mode': 'light',
                'missing_fields': ['primary_color'],
            },
        },
        theme_mode='light',
        missing_fields=['primary_color'],
    )

    next_summary = OrionSiteSummary(
        admin_message='blue is fine now',
        model_status='completed',
        model_input={
            'card_key': 'theme',
            'card_summary': {
                'primary_color': 'blue',
                'accent_color': None,
                'theme_mode': 'light',
                'missing_fields': [],
            },
        },
        color_preferences=['blue'],
        primary_color='blue',
        theme_mode='light',
        missing_fields=[],
    )

    merged = merge_site_config_summary(previous, next_summary)

    assert merged.primary_color == 'blue'
    assert merged.missing_fields == []
