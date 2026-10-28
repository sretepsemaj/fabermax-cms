from __future__ import annotations

from app.core.config import DATA_DIR
from app.schemas.site_import import ImportPlan
from app.services.site_import.workspace import import_workspace, save_plan


def test_an_import_lives_under_its_site_in_the_data_folder() -> None:
    assert import_workspace("site-id", "import-1") == DATA_DIR / "imports" / "sites" / "site-id" / "import-1"


def test_the_plan_is_saved_as_json_and_reads_back() -> None:
    plan = ImportPlan(source="squarespace", source_url="https://studio.example", site_title="Studio")

    path = save_plan(import_workspace("site-id", "import-2"), plan)

    assert ImportPlan.model_validate_json(path.read_text()) == plan
