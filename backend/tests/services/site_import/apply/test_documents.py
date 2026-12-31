from __future__ import annotations

from app.schemas.site_import import ImportBlock, ImportLink, ImportPage
from app.services.site_import.apply.documents import document_extension, page_documents
from app.services.site_import.apply.picture_first import build_picture_first_spec
from app.services.site_import.apply.specs import ApplySpec, PageSpec
from tests.support.helpers.site_import import BASE, PRESS_PDFS, press_page, sample_plan


def _spec(*extra: ImportPage) -> ApplySpec:
    plan = sample_plan()
    plan = plan.model_copy(update={"pages": [*plan.pages, press_page(), *extra]})
    return build_picture_first_spec(plan, collection="jewelry")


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


def test_a_page_of_documents_keeps_its_line_then_a_list_of_links() -> None:
    page = _page(_spec())
    assert _layouts(page) == ["slot_section.text", "slot_section.link_list"]
    assert page.content["sections"][0]["content"]["values"]["body"] == "click on any publication for full text"
    values = page.content["sections"][1]["content"]["values"]
    assert values["title"] == "Selected Press"
    assert [item["link"] for item in values["links"]] == [
        {"document": "southwest-art-july-2008", "label": "Southwest Art, July 2008"},
        {"document": "the-pastel-journal-2001", "label": "The Pastel Journal, 2001"},
    ]


def test_a_page_with_words_keeps_them_before_its_documents() -> None:
    about = ImportPage(
        source_url=f"{BASE}/about-mary", path="/about-mary", title="About Mary", kind="text",
        blocks=[ImportBlock(type="paragraph", text="She painted New Mexico.", html="<p>She painted New Mexico.</p>"),
                ImportBlock(type="paragraph", text="Read the catalog",
                            html='<p><a href="/s/catalog.pdf">Read the catalog</a></p>')],
        links=[ImportLink(text="Read the catalog", href="/s/catalog.pdf")],
    )
    page = _page(_spec(about), "/about-mary")
    assert _layouts(page) == ["slot_section.text", "slot_section.link_list"]
    assert page.content["sections"][0]["content"]["values"]["body"] == "She painted New Mexico."


def test_a_document_linked_from_two_pages_is_downloaded_once() -> None:
    page = ImportPage(source_url=f"{BASE}/a", path="/a", title="A", kind="text",
                      links=[ImportLink(text="Article", href="/s/article.pdf")])
    spec = ApplySpec()
    page_documents(page, spec)
    page_documents(page.model_copy(update={"source_url": f"{BASE}/b"}), spec)
    assert len(spec.documents) == 1
