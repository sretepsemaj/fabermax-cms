"""DES-CRD-7: where a Home's doors sit is saved with that section only; Same as site is absence."""
import pytest

from tests.services.cms_pages.test_doorways_grid import (
    URL,
    content,
    design,
    door,
    payload,
)


def with_position(settings):
    data = content([door(), door(2)])
    data['sections'][0]['settings'] = settings
    return data


def saved_settings(page):
    return page['content']['sections'][0]['settings']


@pytest.mark.parametrize('position', ['centre', 'low'])
def test_a_chosen_position_is_saved_and_read_back(db, operator_client, position):
    design(db)
    page = operator_client.post(URL, json=payload()).json()['data']['page']
    address = f"{URL}/{page['id']}"
    update = operator_client.patch(address, json={'content': with_position({'doors_position': position})})
    assert update.status_code == 200, update.text
    settings = saved_settings(operator_client.get(address).json()['data']['page'])
    assert settings['doors_position'] == position


def test_same_as_site_stores_no_position(db, operator_client):
    design(db)
    page = operator_client.post(URL, json=payload()).json()['data']['page']
    address = f"{URL}/{page['id']}"
    assert 'doors_position' not in saved_settings(page)
    operator_client.patch(address, json={'content': with_position({'doors_position': 'low'})})
    update = operator_client.patch(address, json={'content': with_position({})})
    assert update.status_code == 200, update.text
    assert 'doors_position' not in saved_settings(operator_client.get(address).json()['data']['page'])


@pytest.mark.parametrize('bad', ['', 'same', 'high', 'Centre', None, 1])
def test_an_unknown_position_is_refused_and_nothing_changes(db, operator_client, bad):
    design(db)
    page = operator_client.post(URL, json=payload()).json()['data']['page']
    address = f"{URL}/{page['id']}"
    operator_client.patch(address, json={'content': with_position({'doors_position': 'centre'})})
    before = operator_client.get(address).json()['data']['page']['content']
    refused = operator_client.patch(address, json={'content': with_position({'doors_position': bad})})
    assert refused.status_code == 422, refused.text
    assert operator_client.get(address).json()['data']['page']['content'] == before

