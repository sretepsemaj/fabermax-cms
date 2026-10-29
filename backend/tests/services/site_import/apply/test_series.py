from __future__ import annotations

from app.cms.starters import STARTERS
from app.schemas.site_import import ImportBlock, ImportPage, ImportPlan
from app.services.site_import.apply.onto_starter import build_starter_spec
from app.services.site_import.apply.specs import ApplySpec

BASE = "https://silverwood.example"


def _gallery(path: str, title: str, *alts: str) -> ImportPage:
    blocks = [ImportBlock(type="image", image_url=f"{BASE}/img/{index}.jpg", alt=alt) for index, alt in enumerate(alts)]
    return ImportPage(source_url=f"{BASE}{path}", path=path, title=title, kind="gallery", blocks=blocks)


def _plan(*pages: ImportPage) -> ImportPlan:
    home = ImportPage(source_url=BASE, path="/", title="Home", kind="home", blocks=[])
    return ImportPlan(source="squarespace", source_url=BASE, site_title="Mary Silverwood", pages=[home, *pages], collections=[])


def _spec(plan: ImportPlan, *, series: bool = True) -> ApplySpec:
    return build_starter_spec(plan, STARTERS["maker_studio"], site_name="Mary Silverwood", collection="pastels",
                              collection_label="Pastels", galleries_as_series=series)


def test_galleries_become_series_of_the_collection() -> None:
    spec = _spec(_plan(_gallery("/landscapes-series", "Landscapes of New Mexico", "Forest (341)", "Desert Hues (164)")))
    pieces = [(m.collection, m.category, m.title) for m in spec.media]
    assert pieces == [("pastels", "landscapes", "Forest (341)"), ("pastels", "landscapes", "Desert Hues (164)")]
    assert [p.path for p in spec.pages if p.template == "media"] == ["/pastels", "/pastels/landscapes"]
    assert spec.menu_group is not None and spec.menu_group.paths == ["/pastels/landscapes"]


def test_an_empty_gallery_is_left_out_and_noted() -> None:
    spec = _spec(_plan(_gallery("/white-sands-series", "White Sands is SOLD OUT"), _gallery("/acoma", "Acoma", "Acoma no. 4")))
    assert [p.path for p in spec.pages if p.template == "media"] == ["/pastels", "/pastels/acoma"]
    assert any("White Sands is SOLD OUT" in note and "no photos" in note for note in spec.notes)


def test_without_the_option_galleries_stay_their_own_pages() -> None:
    spec = _spec(_plan(_gallery("/landscapes-series", "Landscapes", "Forest (341)")), series=False)
    assert [p.path for p in spec.pages if p.template == "media"] == ["/landscapes-series"]


def test_long_text_goes_on_in_further_sections_instead_of_being_cut() -> None:
    paragraphs = [ImportBlock(type="paragraph", text=f"Paragraph {n}. " + "word " * 300) for n in range(10)]
    bio = ImportPage(source_url=f"{BASE}/bio", path="/bio", title="Mary Silverwood continued", kind="text", blocks=paragraphs)
    spec = _spec(_plan(bio))
    sections = next(p for p in spec.pages if p.path == "/bio").content["sections"]
    bodies = [s["content"]["values"]["body"] for s in sections]
    assert len(sections) > 1 and all(len(body) <= 5000 for body in bodies)
    assert "Paragraph 9." in bodies[-1] and not any("shortened" in note for note in spec.notes)
