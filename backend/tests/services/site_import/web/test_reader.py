from app.services.site_import.web.reader import read_page
from tests.support.payloads.web_import import ORIGIN, PAGE


def test_reader_keeps_main_content_not_navigation_or_execution() -> None:
    page = read_page(PAGE, ORIGIN + "/")
    text = " ".join(b["text"] for b in page["blocks"])
    assert "Original service paragraph" in text
    for excluded in ("Navigation noise", "Footer noise", "Private form fields", "untrusted"):
        assert excluded not in text


def test_reader_preserves_original_metadata() -> None:
    page = read_page(PAGE, ORIGIN + "/")
    assert page["title"] == "Original title"
    assert page["description"] == "Original description"
    assert len(page["source_sha256"]) == 64


def test_reader_resolves_images_and_reports_disabled_features() -> None:
    page = read_page(PAGE, ORIGIN + "/")
    photo = next(b for b in page["blocks"] if b["type"] == "image")
    assert photo["image_url"] == ORIGIN + "/roof.png"
    assert {f["type"] for f in page["features"]} == {"form", "iframe"}


def test_reader_does_not_guess_main_content_when_no_landmark_exists() -> None:
    page = read_page("<html><body><p>Unclassified</p></body></html>", ORIGIN)
    assert not page["main_found"] and not page["blocks"]
