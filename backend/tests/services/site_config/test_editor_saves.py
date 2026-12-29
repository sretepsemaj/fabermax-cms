"""Admin form writes must not persist the read model's derived theme defaults."""
from copy import deepcopy

import pytest

from app.services.site_config.commands import ensure_site_config_row

URL = '/api/admin/v1/site-config'
PALETTE = {'background': '#ffffff', 'surface': '#eeeeee', 'text': '#111111', 'soft_text': '#555555',
           'brand': '#000000', 'accent': '#000000', 'dark': '#111111', 'source': 'human'}


@pytest.mark.parametrize('history', [
    {},
    {'scale': {}, 'radius': None, 'colors': {'header': {}, 'footer': None}},
    {'scale': {'pictures': 'filled', 'motion': 'lively'}, 'layout': {'content_width': '61rem'},
     'colors': {'page': {'bg': '#fed123'}, 'button': {'text': '#abc123'}},
     'radius': {'card': '7px'}, 'story_words_colors': ['#abcdef']},
])
def test_palette_and_font_saves_do_not_materialize_or_derive_legacy_fields(db, operator_client, history):
    row = ensure_site_config_row(db)
    row.theme_json = deepcopy(history)
    db.commit()
    for title in ['Studio portraits', None]:
        assert operator_client.get(URL).status_code == 200
        db.refresh(row)
        if title:
            assert row.theme_json == history
        response = operator_client.put(URL, json={
            'identity': {'site_name': 'Studio', 'look': 'own'}, 'seo_defaults': {'title': title},
            'theme': {'colors': {'palette': PALETTE}, 'fonts': {'primary': 'arial', 'heading': None}},
        })
        assert response.status_code == 200, response.text
        db.refresh(row)
        assert row.seo_defaults_json['title'] == title
        assert row.theme_json == {**history, 'colors': {**history.get('colors', {}), 'palette': PALETTE},
                                  'fonts': {'primary': 'arial', 'heading': None}}
