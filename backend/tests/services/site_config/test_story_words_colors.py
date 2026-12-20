from copy import deepcopy

from app.services.export.snapshot import build_export_snapshot_db
from app.services.site_config.commands import ensure_site_config_row
from app.services.site_config.queries import get_site_config
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site

URL = "/api/admin/v1/site-config"
KEY = "story_words_colors"


def test_custom_dots_survive_unrelated_updates_and_export_without_changing_palette(db, operator_client):
    row = ensure_site_config_row(db)
    before = deepcopy(row.theme_json)
    colors = ["#abcdef", "#000001"]
    res = operator_client.patch(URL, json={"theme": {KEY: ["#ABCDEF", "#000001"]}})
    assert res.status_code == 200, res.text
    db.refresh(row)
    assert row.theme_json == {**before, KEY: colors}
    for save in (operator_client.patch, operator_client.put):
        res = save(URL, json={"identity": {"site_name": "New name"}, "theme": {}})
        assert res.status_code == 200, res.text
        db.expire_all()
        assert operator_client.get(URL).json()["data"]["theme"][KEY] == colors
        assert build_export_snapshot_db(db)["site_config"]["theme"][KEY] == colors
    other = create_new_site(db, name="Other")
    with use_site(other.id):
        assert KEY not in get_site_config(db).theme.model_dump()
    clear = operator_client.patch(URL, json={"theme": {KEY: []}})
    assert clear.json()["data"]["theme"][KEY] == []
    db.refresh(row)
    assert row.theme_json[KEY] == []


def test_bad_custom_lists_never_replace_saved_dots(db, operator_client):
    full = [f"#{i:06x}" for i in range(12)]
    assert operator_client.patch(URL, json={"theme": {KEY: full}}).status_code == 200
    for bad in (None, "#abc123", {}, [False], [123456], [None], ["#abc"], ["#abcdef00"], ["#123456 "],
                ["#abcdef", "#ABCDEF"], full + ["#123456"]):
        assert operator_client.patch(URL, json={"theme": {KEY: bad}}).status_code == 422
    db.expire_all()
    assert operator_client.get(URL).json()["data"]["theme"][KEY] == full


def test_historical_malformed_dots_do_not_break_reads_or_modify_storage(db):
    row = ensure_site_config_row(db)
    row.theme_json = {**row.theme_json, KEY: {"not": "a list"}}
    db.commit()
    assert KEY not in get_site_config(db).theme.model_dump()
    db.refresh(row)
    assert row.theme_json[KEY] == {"not": "a list"}
