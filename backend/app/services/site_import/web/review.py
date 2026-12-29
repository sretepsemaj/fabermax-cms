"""Private, escaped source/proposal comparison and rendered safety checks."""
from __future__ import annotations

import html
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from app.services.site_demos.html_review import PageFacts


def write_review(dist: Path, report: dict) -> None:
    e = html.escape
    sections = []
    for page in report["pages"]:
        originals = "".join(f'<li><code>{e(b["id"])}</code> {e(b["type"])}: {e(b.get("text") or b.get("image_url") or "")}</li>' for b in page["original_blocks"])
        details = e(json.dumps({k: page[k] for k in ("decisions", "corrections", "unmapped_text_blocks", "source_images")}, indent=2))
        sections.append(f'''<article><h2><a href="{e(page['path'], quote=True)}">{e(page['path'])}</a></h2>
<p>Source: {e(page['source_url'])}</p>
<table><tr><th>Metadata</th><th>Original</th><th>Proposed</th></tr>
<tr><th>Title</th><td>{e(page['before']['title'])}</td><td>{e(page['proposed']['title'])}</td></tr>
<tr><th>Description</th><td>{e(page['before']['description'])}</td><td>{e(page['proposed']['description'])}</td></tr>
<tr><th>H1 headings</th><td>{page['before']['h1_count']}</td><td>1: {e(page['proposed']['heading'])}</td></tr></table>
<ul>{''.join('<li>'+e(issue)+'</li>' for issue in page['issues'])}</ul>
<details><summary>Original extracted content</summary><ol>{originals}</ol></details>
<details><summary>Content decisions, edits and image coverage</summary><pre>{details}</pre></details></article>''')
    folder = dist / "_review"
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive">
<title>Private migration review</title><style>
body{{font:16px/1.6 system-ui;margin:2rem auto;padding:0 1rem;max-width:76rem;background:#faf8f4;color:#202c32}}
article{{border-top:1px solid #bbb;margin-top:3rem;padding-top:1rem}}table{{width:100%;border-collapse:collapse;table-layout:fixed}}
th,td{{text-align:left;vertical-align:top;padding:.75rem;border:1px solid #ccc;overflow-wrap:anywhere}}th:first-child{{width:15%}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere}}summary{{cursor:pointer;padding:1rem 0}}a{{color:inherit}}
@media(max-width:600px){{table,tr,td,th{{display:block;width:auto!important}}}}
</style></head><body><h1>Private migration review</h1><p><a href="/">Open the proposed homepage</a></p>
<p>{report['page_count']} content pages. No live enquiries, owner invitation or publication. This is not an owner-approved redesign.</p>
<ul>{''.join('<li>'+e(note)+'</li>' for note in report['notes'])}</ul>
<p>Image capture status: {e(json.dumps(report['image_status']))}</p>
<details><summary>Every discovered URL and its proposal status</summary><pre>{e(json.dumps(report['inventory'], indent=2))}</pre></details>
{''.join(sections)}</body></html>''')


def check_build(dist: Path, snapshot: dict, origin: str) -> dict:
    errors = []
    for page in snapshot["pages"]["items"]:
        path = page["path"]
        file = dist / path.strip("/") / "index.html"
        if not file.is_file():
            errors.append(f"{path}: missing page")
            continue
        document = file.read_text()
        facts = PageFacts()
        facts.feed(document)
        if facts.title != page["seo_title"] or facts.meta.get("description", "") != page["seo_description"]:
            errors.append(f"{path}: metadata differs from proposal")
        picture_home = page.get('template') == 'home' and 'class="h-page' in document
        if facts.h1_count != (0 if picture_home else 1) or facts.forms or facts.iframes or facts.missing_alt:
            errors.append(f"{path}: heading/form/embed/image-description check failed")
        if "noindex" not in facts.meta.get("robots", "") or "Private migration study" not in document:
            errors.append(f"{path}: preview safeguards missing")
        if facts.canonical.rstrip("/") != (origin + path).rstrip("/"):
            errors.append(f"{path}: canonical is not the local proposal URL")
        for ref in facts.references:
            if ref.startswith("#"):
                continue
            url = urlsplit(ref)
            if url.scheme not in ("", "http", "https") or (url.netloc and url.netloc != urlsplit(origin).netloc):
                errors.append(f"{path}: outgoing reference/action: {ref}")
                continue
            target = (dist / unquote(url.path).lstrip("/")).resolve()
            if not target.is_relative_to(dist.resolve()) or (not target.is_file() and not (target / "index.html").is_file()):
                errors.append(f"{path}: unresolved local reference: {ref}")
    return {"page_count": len(snapshot["pages"]["items"]), "passed": not errors, "errors": errors}
