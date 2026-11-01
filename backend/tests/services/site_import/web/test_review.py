from pathlib import Path

from app.services.site_import.web.mapping import build_snapshot
from app.services.site_import.web.proposal import Proposal
from app.services.site_import.web.review import check_build, write_review
from tests.support.payloads.web_import import sample_capture


def test_source_review_escapes_original_content(tmp_path: Path) -> None:
    capture = sample_capture()
    capture["pages"][0]["title"] = '<script>alert("source")</script>'
    _, report = build_snapshot(capture, {}, Proposal(site_name="Example Roofing"))
    write_review(tmp_path, report)
    document = (tmp_path / "_review/index.html").read_text()
    assert "<script>" not in document
    assert "&lt;script&gt;" in document
    assert 'content="noindex,nofollow,noarchive"' in document


def test_rendered_preview_rejects_live_contacts_and_embeds(tmp_path: Path) -> None:
    snapshot = {"pages": {"items": [{"path": "/", "seo_title": "Proposal", "seo_description": "Draft"}]}}
    (tmp_path / "index.html").write_text('''<html><head><title>Proposal</title><meta name="description" content="Draft">
<meta name="robots" content="noindex"><link rel="canonical" href="http://127.0.0.1:8787/"></head>
<body>Private migration study<h1>Proposal</h1><a href="tel:5555555555">Call</a><iframe src="https://video.example/"></iframe></body></html>''')
    report = check_build(tmp_path, snapshot, "http://127.0.0.1:8787")
    assert not report["passed"]
    assert any("outgoing reference" in error for error in report["errors"])
    assert any("embed" in error for error in report["errors"])
