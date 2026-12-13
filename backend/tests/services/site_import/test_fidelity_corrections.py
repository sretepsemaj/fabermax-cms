"""Bounded descriptions, rich text and structural omissions."""
import re
from html import unescape

from app.schemas.site_import import ImportPage, ImportPlan
from app.services.site_import.apply.descriptions import prepare_descriptions
from app.services.site_import.apply.picture_first import build_picture_first_spec
from app.services.site_import.apply.text_chunks import split_rich_text
from app.services.site_import.squarespace.fidelity_html import read_fidelity_html

BASE = "https://studio.example/about"


def plain(value):
    return unescape(re.sub("<[^>]*>", " ", value)).split()


def test_structural_wrappers_never_hide_real_unsupported_descendants():
    body = '<div class="sqs-block-content" id="layout"><div class="sqs-block-spacer"></div><div class="sqs-block-horizontalrule"><hr></div>'
    body += '<div class="sqs-block-image sqs-block-website-component"><img src="/kept.png" alt="Kept"><video id="nested-video"></video></div>'
    for kind in ("form", "audio", "embed", "code", "mystery"):
        inner = {"form": "<form><input></form>", "audio": "<audio></audio>", "embed": "<iframe></iframe>",
                 "code": "<code>Code words</code>", "mystery": "Unknown visible words"}[kind]
        body += f'<div class="sqs-block-{kind}" id="{kind}">{inner}</div>'
    result = read_fidelity_html(body + '</div><img id="unplaced">', BASE)
    assert {r["part"] for r in result.omissions} == {"nested-video", "form", "audio", "embed", "code", "mystery", "unplaced"}
    assert "Unknown visible words" in " ".join(b.text for b in result.blocks)
    assert any(b.type == "image" and b.alt == "Kept" for b in result.blocks)


def test_alt_priority_whole_word_limit_and_no_new_visible_title():
    title = "Own title " * 80
    result = read_fidelity_html('<h2>Previous heading</h2><section><img src="/1.png" title="' + title + '">'
                               '<h2>Section heading</h2><img src="/2.png" alt="Source description"></section>'
                               '<section><img src="/3.png"><h2>Following heading</h2></section>'
                               '<section><img src="/4.png"></section>', BASE)
    page = ImportPage(source_url=BASE, path="/about", title="About", kind="text", blocks=result.blocks)
    spec = build_picture_first_spec(ImportPlan(source="squarespace", source_url="https://studio.example", site_title="Studio", pages=[page]))
    original_titles = [m.title for m in spec.media]
    prepare_descriptions(spec, "Effective Studio")
    assert spec.media[0].alt_text == " ".join(title.split()[:60])
    assert len(spec.media[0].alt_text) <= 300
    assert [m.alt_text for m in spec.media[1:]] == ["Source description", "Following heading", "Previous heading"]
    assert [m.title for m in spec.media] == original_titles
    assert len(spec.not_moved) == 3
    prepare_descriptions(spec, "Effective Studio")
    assert len(spec.not_moved) == 3


def test_rich_single_paragraph_keeps_links_entities_and_word_order():
    body = '<p><strong>Start &amp; keep &lt;br&gt;</strong> ' + '<a href="https://outside.example/?a=1&amp;b=2">' + " ".join(
        f"Sentence {index} has several complete words." for index in range(90)) + '</a> End.</p>'
    chunks = split_rich_text(body, 400)
    assert len(chunks) > 1 and all(len(chunk) <= 400 for chunk in chunks)
    assert plain(" ".join(chunks)) == plain(body)
    assert all(chunk.count('<a ') == chunk.count('</a>') for chunk in chunks)
    assert all(chunk.endswith('</p>') for chunk in chunks)
    assert all('href="https://outside.example/?a=1&amp;b=2"' in chunk for chunk in chunks)


def test_pictured_long_text_spills_adjacent_without_repeating_photo_or_title():
    paragraphs = [" ".join(f"paragraph{i}word{j}" for j in range(230)) for i in range(4)]
    body = '<h2>Story heading</h2><img src="/1.png" alt="Real description">' + ''.join(f'<p>{p}</p>' for p in paragraphs)
    body += ''.join(f'<img src="/{i}.png" alt="Picture {i}">' for i in range(2, 7))
    result = read_fidelity_html(body, BASE)
    page = ImportPage(source_url=BASE, path="/about", title="About", kind="text", blocks=result.blocks)
    spec = build_picture_first_spec(ImportPlan(source="squarespace", source_url="https://studio.example", site_title="Studio", pages=[page]))
    sections = spec.pages[0].content["sections"]
    assert sections[0]["layout"] == "slot_section.feature_split"
    assert all(s["layout"] == "slot_section.text" for s in sections[1:4])
    assert len(spec.media) == 4
    assert len([r for r in spec.not_moved if "more than four" in r["reason"]]) == 2
    values = [s["content"]["values"] for s in sections]
    assert plain(' '.join(v.get("title", "") + ' ' + v.get("story", v.get("body", "")) for v in values)) == ("Story heading " + ' '.join(paragraphs)).split()
    for paragraph in paragraphs:
        assert sum(paragraph in v.get("body", v.get("story", "")) for v in values) == 1
