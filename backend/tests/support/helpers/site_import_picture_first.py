"""Synthetic Mary-like source and recursive persisted drawable-content assertions."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterator
from html import unescape
from typing import Any

from app.cms.picture_first_draws import DRAWS
from app.services.site_import.fetch import ImportFetchError
from tests.support.helpers.site_import import (
    BASE,
    PDF_BYTES,
    SQUARESPACE,
    FixtureFetcher,
    png_bytes,
)

GALLERIES = ["/desert-greens", "/landscapes-series", "/white-sands"]
NAV = [("/contact", "Write to the studio"), ("/portfolios", "See the work")]


def picture_first_source(*, found_email=False):
    definitions = json.loads((SQUARESPACE / "picture-first-pages.json").read_text())
    home = {"title": "Home", "type": "gallery", "items": [
        {"id": f"home-{i}", "title": f"Home view {i}", "assetUrl": f"https://images.example/home-{i}.png",
         "fullUrl": f"/slideshow/home-view-{i}"} for i in range(1, 9)]}
    definitions = {"/": home, "/slideshow": home, **definitions}
    definitions["/many-pictures"] = {"title": "More pictures", "body": "<p>Before the pictures.</p>" + "".join(
        f'<img src="https://images.example/extra-{i}.png" alt="Extra picture {i}"><h2>Picture heading {i}</h2>'
        f'<p>Picture words {i}.</p>' for i in range(1, 7)) +
        '<p>Before the video.</p><div class="sqs-block sqs-block-video"><iframe src="https://video.example/embed"></iframe></div><p>After the video.</p>'}
    if found_email:
        definitions["/contact"]["body"] += '<p><a href="mailto:found@studio.example">Write directly</a></p>'
    bodies = {"/": (SQUARESPACE / "picture-first-home.html").read_text()}
    paths = list(definitions)
    assets = set()
    for path, page in definitions.items():
        data = {"website": {"siteTitle": "Synthetic Studio"},
                "collection": {"title": page["title"], "typeName": page.get("type", "page"), "fullUrl": path},
                "mainContent": page.get("body", ""), "items": page.get("items", [])}
        bodies[path + "?format=json"] = json.dumps(data)
        for item in data["items"]:
            paths.append(item["fullUrl"])
            assets.add(item["assetUrl"])
        assets.update(re.findall(r'https://images.example/[^\s\"\'<>]+', data["mainContent"]))
    bodies["/sitemap.xml"] = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
        f"<url><loc>{BASE}{path}</loc></url>" for path in dict.fromkeys(paths)) + "</urlset>"
    return bodies, assets, definitions


class PictureFirstFetcher(FixtureFetcher):
    def get_text(self, url):
        self.requested.append(url)
        path = url.removeprefix(BASE)
        if path not in self.overrides:
            raise ImportFetchError("Missing fixture: " + url)
        return self.overrides[path]


def save_picture_first_source(folder, bodies, assets):
    (folder / "raw").mkdir(parents=True)
    for path, body in bodies.items():
        url = BASE + path
        key = hashlib.sha256(url.encode()).hexdigest()[:16]
        (folder / "raw" / f"{key}.txt").write_text(url + "\n" + body)
    (folder / "plan.json").write_text(json.dumps({"source_url": BASE}))
    for directory, key, urls, extension, raw in [
        ("pictures", "downloaded", sorted(assets), "png", png_bytes()),
        ("documents", "documents", [BASE + "/s/first.pdf", BASE + "/s/second.pdf"], "pdf", PDF_BYTES),
    ]:
        dest = folder / directory
        dest.mkdir()
        entries = []
        for i, url in enumerate(urls):
            filename = f"asset-{i}.{extension}"
            (dest / filename).write_bytes(raw)
            entries.append({"source": url, "file": filename})
        (dest / "manifest.json").write_text(json.dumps({key: entries}))


def unsupported_description():
    return (SQUARESPACE / "picture-first-unsupported.html").read_text()


def run_picture_first_cli(db, tmp_path, monkeypatch, bodies, assets, *, source, apply=True):
    """Real CLI with fake live acquisition or a read-only saved source."""
    from app.services.site_config.commands import ensure_site_config_row
    from app.services.sites.commands import create_site
    from app.services.sites.context import use_site
    from app.utils.scripts import import_squarespace as cli
    from tests.support.helpers.site_import_saved import snapshot

    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **k: PictureFirstFetcher(overrides=bodies))
    workspace = tmp_path / "new-run"
    workspace.mkdir()
    monkeypatch.setattr(cli, "import_workspace", lambda *a: workspace)
    site = create_site(db, name="Finding regression")
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "picture_first"}
        db.commit()
    args = ["--site", site.slug, "--starter", "maker_studio", "--collection", "ignored",
            "--contact-email", "owner@example.test"]
    folder = tmp_path / "source"
    before = None
    if source == "saved":
        save_picture_first_source(folder, bodies, assets)
        before = snapshot(folder)
        args += ["--saved", str(folder)]
    else:
        args += ["--from", BASE]
    assert cli.main(args + (["--apply"] if apply else [])) == 0
    if before is not None:
        assert snapshot(folder) == before
    db.expire_all()
    return site, workspace


def dictionaries(value: object) -> Iterator[dict[str, Any]]:
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from dictionaries(child)
    elif isinstance(value, list):
        for child in value:
            yield from dictionaries(child)


def page_values(page):
    return [s["content"]["values"] for s in page.content_json.get("sections", [])]


def words(page):
    chunks = []
    for values in page_values(page):
        for key in ("title", "body", "story", "intro"):
            chunks.append(values.get(key, ""))
        chunks.extend(item["link"]["label"] for item in values.get("links", []))
    return " ".join(unescape(re.sub("<[^>]+>", " ", " ".join(chunks))).split())


def assert_ordered_words(page, phrases):
    body = words(page)
    cursor = 0
    for phrase in phrases:
        found = body.find(phrase, cursor)
        assert found >= 0, (page.path, phrase, body)
        cursor = found + len(phrase)


def assert_drawable(page):
    def check(value, policy):
        if policy is True:
            return
        if isinstance(policy, str):
            defaults = DRAWS["transport"]["defaults"]
            allowed = DRAWS["transport"]["image" if policy == "image" else "link"]
            for key, child in value.items():
                assert key in allowed or child == defaults.get(key), (key, child)
            if policy == "siteLink":
                assert value["href"].startswith("/") and not value["href"].startswith("//")
        elif isinstance(policy, list):
            for child in value:
                check(child, policy[0])
        else:
            for key, child in value.items():
                if key in policy:
                    check(child, policy[key])
                else:
                    assert child in (None, "", [], {}), (page.path, key, child)

    content = page.content_json
    policy = DRAWS["write"]["pages"][page.template]
    for key, value in content.items():
        if key in policy:
            check(value, policy[key])
        elif page.template == "media" and key in DRAWS["write"]["mediaDefaults"]:
            assert value == DRAWS["write"]["mediaDefaults"][key]
        else:
            assert value in (None, "", [], {})
    for section in content.get("sections", []):
        policy = DRAWS["write"]["home" if page.template == "home" else "story"]
        assert section["layout"] in policy
        check(section["content"]["values"], policy[section["layout"]])
