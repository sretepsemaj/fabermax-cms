"""Browser proof that a saved one-page family has working reusable navigation."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from app.services.site_demos.serve import local_server


def review_family(dist: Path, output: Path, *, base_path: str = "/blueprint") -> dict:
    from playwright.sync_api import sync_playwright

    output.mkdir(parents=True, exist_ok=True)
    cases, outgoing = [], []
    with tempfile.TemporaryDirectory(prefix="family-review-") as temporary:
        root = Path(temporary)
        route = base_path.strip("/")
        if not route or "/" in route or route in {".", ".."}:
            raise ValueError("The family review uses one simple local path")
        (root / route).symlink_to(dist.resolve(), target_is_directory=True)
        with local_server(root) as origin, sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                for width in (390, 768, 1440):
                    page = browser.new_page(viewport={"width": width, "height": 1000}, reduced_motion="reduce")

                    def guard(request):
                        if urlsplit(request.request.url).netloc != urlsplit(origin).netloc:
                            outgoing.append(request.request.url)
                            request.abort()
                        else:
                            request.continue_()

                    page.route("**/*", guard)
                    page.goto(origin + "/" + route + "/", wait_until="networkidle")
                    page.evaluate("""async()=>{for(const i of document.images)i.loading='eager';await Promise.all([...document.images].map(i=>i.decode().catch(()=>null)));await document.fonts.ready;}""")
                    facts = page.evaluate("""()=>({
                        overflow:document.documentElement.scrollWidth>innerWidth,
                        h1:document.querySelectorAll('h1').length,
                        broken_images:[...document.images].filter(i=>!i.naturalWidth).length,
                        forms:document.querySelectorAll('form,iframe').length,
                        anchors:['services','work','approach','enquiry'].every(key=>document.getElementById('section-'+key)),
                        bad_links:[...document.querySelectorAll('a[href]')].filter(a=>a.hash&&!document.getElementById(a.hash.slice(1))).length,
                        family_header:Boolean(document.querySelector('.brand-action-header')),
                        family_footer:Boolean(document.querySelector('.brand-navigation-footer'))
                    })""")
                    page.screenshot(path=str(output / f"family-top-{width}.png"), animations="disabled")
                    page.screenshot(path=str(output / f"family-full-{width}.png"), full_page=True, animations="disabled")
                    page.locator('.hero-actions a').first.click()
                    facts["enquiry_jump"] = page.evaluate("location.hash==='#section-enquiry'")
                    question = page.locator('.enquiry-brief summary')
                    question.focus()
                    page.keyboard.press("Enter")
                    facts["disclosure"] = question.evaluate("el=>el.parentElement.open")
                    if width < 1024:
                        menu = page.locator('[data-brand-mobile-menu]')
                        menu.locator('summary').focus()
                        page.keyboard.press("Enter")
                        opened = menu.evaluate("el=>el.open")
                        page.keyboard.press("Escape")
                        facts["mobile_menu"] = opened and not menu.evaluate("el=>el.open")
                    cases.append({"width": width, **facts})
                    page.close()
            finally:
                browser.close()
    report = {"cases": cases, "outgoing_requests": outgoing, "passed": not outgoing and all(
        not c["overflow"] and c["h1"] == 1 and not c["broken_images"] and not c["forms"] and c["anchors"]
        and not c["bad_links"] and c["family_header"] and c["family_footer"] and c["enquiry_jump"]
        and c["disclosure"] and c.get("mobile_menu", True) for c in cases
    )}
    (output / "checks.json").write_text(json.dumps(report, indent=2))
    if not report["passed"]:
        raise ValueError(f"Saved family review failed; see {output / 'checks.json'}")
    return report
