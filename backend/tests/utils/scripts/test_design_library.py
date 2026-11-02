import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Site
from app.utils.scripts.design_library import main


def test_catalog_lists_blueprint_without_creating_a_site(db: Session, capsys) -> None:
    assert main(["--json"]) == 0
    catalog = json.loads(capsys.readouterr().out)
    assert any(item["key"] == "blueprint_one_page" for item in catalog)
    assert db.scalars(select(Site)).all() == []
