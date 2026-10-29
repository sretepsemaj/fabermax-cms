from __future__ import annotations

from app.cms.starters import STARTERS
from app.schemas.site_import import ImportBlock, ImportLink, ImportPage
from app.services.site_import.apply.documents import document_extension, page_documents
from app.services.site_import.apply.onto_starter import build_starter_spec
from app.services.site_import.apply.specs import ApplySpec, PageSpec
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import (
    BASE,
    PRESS_PDFS,
    FixtureFetcher,
    with_press_page,
)


def _spec(*extra: ImportPage) -> ApplySpec:
    plan = with_press_page(read_squarespace_site(BASE, FixtureFetcher()))
    plan = plan.model_copy(update={"pages": [*plan.pages, *extra]})
    return build_starter_spec(plan, STARTERS["maker_studio"], site_name="Studio Example", collection="jewelry", collection_label="Jewelry")


def _page(spec: ApplySpec, path: str = "/selected-press") -> PageSpec:
    return next(page for page in spec.pages if page.path == path)


def _layouts(page: PageSpec) -> list[str]:
    return [section["layout"] for section in page.content["sections"]]


def test_document_extension_knows_pdf_links_in_any_case() -> None:
    assert document_extension("/s/Southwest%20Art.PDF") == "pdf"
    assert document_extension("https://static1.squarespace.com/static/1/t/2/Article.pdf?download=1") == "pdf"


def test_document_extension_ignores_pages_and_images() -> None:
    assert document_extension("/selected-press") is None
    assert document_extension("https://images.example/photo.jpg") is None


def test_each_linked_document_is_to_be_downloaded_from_its_full_address() -> None:
    spec = _spec()
    assert [document.url for document in spec.documents] == list(PRESS_PDFS)
    assert [document.title for document in spec.documents] == ["Southwest Art, July 2008", "The Pastel Journal, 2001"]


def test_a_page_of_documents_becomes_a_list_of_links_under_its_line() -> None:
    page = _page(_spec())
    assert _layouts(page) == ["slot_section.link_list"]
    values = page.content["sections"][0]["content"]["values"]
    assert values["title"] == "Selected Press"
    assert values["intro"] == "click on any publication for full text"
    assert [item["link"] for item in values["links"]] == [
        {"document": "southwest-art-july-2008", "label": "Southwest Art, July 2008"},
        {"document": "the-pastel-journal-2001", "label": "The Pastel Journal, 2001"},
    ]


def test_a_page_with_words_lists_its_documents_after_them() -> None:
    long_text = ImportPage(
        source_url=f"{BASE}/about", path="/about-mary", title="About Mary", kind="text",
        blocks=[ImportBlock(type="heading", text="Her life"), ImportBlock(type="paragraph", text="She painted New Mexico."),
                ImportBlock(type="paragraph", text="Read the catalog")],
        links=[ImportLink(text="Read the catalog", href="/s/catalog.pdf")],
    )
    page = _page(_spec(long_text), "/about-mary")
    assert _layouts(page) == ["slot_section.text", "slot_section.link_list"]
    assert page.content["sections"][0]["content"]["values"]["body"] == "She painted New Mexico."


def test_a_document_linked_from_two_pages_is_downloaded_once() -> None:
    page = ImportPage(source_url=f"{BASE}/a", path="/a", title="A", kind="text",
                      links=[ImportLink(text="Article", href="/s/article.pdf")])
    spec = ApplySpec()
    page_documents(page, spec)
    page_documents(page.model_copy(update={"source_url": f"{BASE}/b"}), spec)
    assert len(spec.documents) == 1
