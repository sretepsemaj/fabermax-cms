"""A normal editor save can edit drawn words without resetting stored gallery/slot data."""
from copy import deepcopy

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.templates.media import DEFAULT_CONTENT
from tests.support.payloads.cms_pages import (
    ADMIN_PAGES_URL,
    sections_content,
    seed_page_row,
)


def test_drawn_words_save_again_and_again_with_the_layout_settings_kept(db, operator_client):
    key = 'slot_section.feature_split'
    builtin = BUILTIN_LAYOUTS[key]
    settings = {'variant': 'photo_right', 'anchor': 'portrait'}
    story = {'id': 'story', 'type': 'slot_section', 'layout': key, 'settings': settings,
             'content': {'source': builtin.source, 'css': builtin.css, 'values': {'story': 'First'}}}
    row = seed_page_row(db, '/words', template='content', content_json=sections_content(story))
    url = f'{ADMIN_PAGES_URL}/{row.id}'
    for words in ('Edited', 'Edited again'):
        content = operator_client.get(url).json()['data']['page']['content']
        content['sections'][0]['content']['values']['story'] = words
        response = operator_client.patch(url, json={'content': content})
        assert response.status_code == 200, response.text
        db.refresh(row)
        assert row.content_json is not None
        [edited] = row.content_json['sections']
        assert edited['settings'] == settings
        assert edited['content']['source'] == builtin.source and edited['content']['css'] == builtin.css
        assert edited['content']['values']['story'] == words


def test_gallery_editor_repeated_header_saves(db, operator_client):
    stored = deepcopy(DEFAULT_CONTENT)
    stored['source']['collection'] = 'old-gallery'
    stored['display']['layout_variant'] = 'flow'
    stored['page_header']['eyebrow'] = 'Small label'
    stored['links'] = [{'label': 'Earlier work', 'href': '/earlier', 'target_type': 'external_url', 'page_id': None}]
    row = seed_page_row(db, '/work/portraits', template='media', content_json=stored)
    url = f'{ADMIN_PAGES_URL}/{row.id}'
    for heading in ['New portraits', '']:
        content = operator_client.get(url).json()['data']['page']['content']
        content['page_header']['heading'] = heading
        result = operator_client.patch(url, json={'content': content})
        assert result.status_code == 200, result.text
        db.refresh(row)
        assert row.content_json == {**stored, 'page_header': {**stored['page_header'], 'heading': heading}}
