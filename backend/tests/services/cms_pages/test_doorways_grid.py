"""DES-HOM-2 / DES-GAL-5: synthetic HTTP and raw service writes, no live database."""
from copy import deepcopy

import pytest

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.commands import create_admin_page_db, update_admin_page_db
from app.services.cms_pages.errors import CmsPageError
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.context import use_site
from tests.support.payloads.cms_pages import page_payload, sections_content

URL = '/api/admin/v1/pages'

def design(db):
    config = ensure_site_config_row(db)
    config.identity_json = {**config.identity_json, 'page_design': 'picture_first'}
    db.commit()

def door(i=1):
    return {'photo': {'source': 'path', 'path': f'/media/door-{i}.svg', 'alt': f'Photo {i}'}, 'title': f'Door {i}', 'action': {'label': f'Enter {i}', 'href': '/work/studies' if i % 2 else 'https://outside.example/work', 'target_type': 'external_url', 'page_id': None}}

def content(doors):
    return sections_content({'id': 'doors', 'type': 'slot_section', 'layout': 'slot_section.doorways', 'content': {'values': {'doors': doors}}})

def payload(template='home'):
    result = page_payload('/' if template == 'home' else '/work/studies', template=template)
    result['content'] = content([door(), door(2)]) if template == 'home' else {'show_page_header': False, 'page_header': {'heading': 'Studies', 'intro': 'Saved words'}, 'opens_as': 'grid'}
    return result

def saved_doors(page):
    return page['content']['sections'][0]['content']['values']['doors']

def meaningful(items):
    return [(i['photo']['path'], i['photo']['alt'], i['title'], i['action']['label'], i['action']['href']) for i in items]

def test_doors_real_http_save_reorder_edit_remove_and_read(db, operator_client):
    design(db)
    data = payload()
    response = operator_client.post(URL, json=data)
    assert response.status_code == 201, response.text
    page = response.json()['data']['page']
    assert meaningful(saved_doors(page)) == meaningful(data['content']['sections'][0]['content']['values']['doors'])
    address = f"{URL}/{page['id']}"
    values = [door(i) for i in [4, 2, 1, 3]]
    values[0]['title'] = 'Edited first'
    values[0]['photo']['alt'] = 'Edited alt'
    values[0]['action']['label'] = 'Edited button'
    update = operator_client.patch(address, json={'content': content(values)})
    assert update.status_code == 200, update.text
    assert meaningful(saved_doors(operator_client.get(address).json()['data']['page'])) == meaningful(values)
    update = operator_client.patch(address, json={'content': content(values[:1])})
    assert update.status_code == 200, update.text
    assert meaningful(saved_doors(update.json()['data']['page'])) == meaningful(values[:1])
    assert operator_client.patch(address, json={'content': sections_content()}).status_code == 200


def invalid_contents():
    yield content(None)
    yield content({})
    yield content([None])
    for count in [0, 5]:
        yield content([door(i) for i in range(count)])
    for path in [('photo', 'alt'), ('photo', 'path'), ('title',), ('action', 'label'), ('action', 'href')]:
        for bad in ['', None, 23]:
            d = door()
            target = d
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = bad
            yield content([d])
    for href in ['javascript:alert(1)', 'data:text/html,no', 'http://outside.example', '//outside.example', 'mailto:x@example.test', 'ftp://outside.example/a', '/a/../secret', 'https://user:pass@outside.example']:
        d = door()
        d['action']['href'] = href
        yield content([d])
    for where in ['door', 'photo', 'action']:
        d = door()
        target = d if where == 'door' else d[where]
        target['unknown_field'] = 'must not disappear'
        yield content([d])
    for where in ['door', 'photo', 'action']:
        d = door()
        target = d if where == 'door' else d[where]
        target['unknown_empty'] = None
        yield content([d])
    d = door()
    d['photo']['shape'] = 'square'
    yield content([d])

@pytest.mark.parametrize('bad', list(invalid_contents()))
def test_invalid_doors_are_atomic(db, operator_client, bad):
    design(db)
    response = operator_client.post(URL, json=payload())
    assert response.status_code == 201, response.text
    page = response.json()['data']['page']
    address = f"{URL}/{page['id']}"
    before = operator_client.get(address).json()['data']['page']
    refused = operator_client.patch(address, json={'title': 'Must not change', 'content': bad})
    assert refused.status_code == 422, refused.text
    row = db.get(CmsPage, page['id'])
    with pytest.raises(CmsPageError):
        update_admin_page_db(db, row, CmsPageUpdate(title='Must not change', content=bad))
    db.refresh(row)
    assert row.title == before['title']
    after = operator_client.get(address).json()['data']['page']
    assert after['title'] == before['title']
    assert after['content'] == before['content']


def test_opens_as_http_defaults_choices_and_atomic_refusal(db, operator_client):
    design(db)
    data = payload('media')
    result = operator_client.post(URL, json=data)
    assert result.status_code == 201, result.text
    page = result.json()['data']['page']
    address = f"{URL}/{page['id']}"
    for value in ['grid', 'gallery', None]:
        candidate = deepcopy(data['content'])
        if value is None:
            candidate.pop('opens_as')
        else:
            candidate['opens_as'] = value
        response = operator_client.patch(address, json={'content': candidate})
        assert response.status_code == 200, response.text
        read = operator_client.get(address).json()['data']['page']['content']
        assert read.get('opens_as', 'gallery') == (value or 'gallery')
        assert read['show_page_header'] is False
        assert read['page_header']['intro'] == 'Saved words'
    before = operator_client.get(address).json()['data']['page']
    for bad in ['flow', 'drawer', '', True, 1, [], {}, None]:
        candidate = {**data['content'], 'opens_as': bad}
        response = operator_client.patch(address, json={'title': 'Must not change', 'content': candidate})
        assert response.status_code == 422, response.text
        after = operator_client.get(address).json()['data']['page']
        assert after['title'] == before['title']
        assert after['content'] == before['content']


def test_duplicate_sections_tenant_and_default_shapes(db, operator_client, sites):
    design(db)
    data = payload()
    duplicate = deepcopy(data)
    duplicate['content']['sections'] *= 2
    assert operator_client.post(URL, json=duplicate).status_code == 422
    page = create_admin_page_db(db, CmsPageCreate(**data))
    for value in [page, db.get(CmsPage, page['id'])]:
        with use_site(sites.customer.site.id), pytest.raises(CmsPageError, match='not found'):
            update_admin_page_db(db, value, CmsPageUpdate(title='Cross tenant'))
    from app.schemas.page_content.media import MediaPageContent
    assert 'opens_as' not in MediaPageContent().model_dump()
    for choice in ['gallery', 'grid']:
        assert MediaPageContent.model_validate({'opens_as': choice}).model_dump()['opens_as'] == choice


def test_direct_services_and_home_only_layout(db, operator_client):
    design(db)
    row = create_admin_page_db(db, CmsPageCreate(**payload()))
    assert row is not None
    result = update_admin_page_db(db, row, CmsPageUpdate(content=content([door(3)])))
    assert result is not None
    for template in ['content', 'contact']:
        data = page_payload('/wrong-' + template, template=template)
        data['content'] = content([door()])
        response = operator_client.post(URL, json=data)
        assert response.status_code == 422, response.text
