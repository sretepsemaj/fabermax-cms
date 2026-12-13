"""Made-up saved-copy findings; no real artist source or network."""
import json

from tests.support.helpers.site_import_picture_first import picture_first_source

PARAGRAPHS = [" ".join(f"paragraph{i}word{j}" for j in range(230)) + "." for i in range(4)]
SINGLE = " ".join(" ".join(f"sentence{i}word{j}" for j in range(35)) + "." for i in range(24))
CAPTION = "The pale desert series is sold out."
EXTERNAL = "https://outside.example/collection?view=all&kind=pastel"


def fidelity_source():
    bodies, assets, _ = picture_first_source()
    for path in ("/", "/slideshow"):
        data = json.loads(bodies[path + "?format=json"])
        for item in data["items"]:
            item["title"] = item["altText"] = ""
        bodies[path + "?format=json"] = json.dumps(data)
    changes = {
        "/about": '<div class="sqs-block-content" id="layout"><section><h2>Ada Painter</h2>'
        '<div class="sqs-block-image sqs-block-website-component"><img src="https://images.example/about-1.png" alt=""></div>'
        '<p>First story.</p></section><div class="sqs-block-spacer"></div><div class="sqs-block-horizontalrule"><hr></div>'
        '<section><img src="https://images.example/about-2.png" alt=""><h2>Rowan Potter</h2><p>Second story.</p></section>'
        '<section><img src="https://images.example/kept.png" alt="Original description"><p>Third story.</p></section>'
        '<section><img src="https://images.example/titled.png" title="Own title" alt=""><p>Fourth story.</p></section></div>',
        "/contact": '<div class="sqs-block-content"><h2>Visit the studio</h2><p>Before the form.</p>'
        '<div class="sqs-block-form" id="real-form"><form><input><button>Send</button></form></div><p>After the form.</p>'
        '<div class="sqs-block-image sqs-block-website-component"><img src="https://images.example/contact.png" alt=""></div></div>',
        "/page-3": '<h2>Long studio story</h2>' + ''.join(f'<p>{p}</p>' for p in PARAGRAPHS),
        "/many-pictures": '<h2>Single paragraph story</h2><p>' + SINGLE + '</p>',
    }
    hub = json.loads(bodies["/portfolios?format=json"])["mainContent"]
    changes["/portfolios"] = (f'<div class="sqs-block-content">{hub}<p>{CAPTION}</p>'
                             f'<p><a href="{EXTERNAL.replace("&", "&amp;")}">Outside collection</a></p>'
                             '<p><a href="/s/first.pdf">Studio article</a></p></div>')
    for path, html in changes.items():
        data = json.loads(bodies[path + "?format=json"])
        data["mainContent"] = html
        bodies[path + "?format=json"] = json.dumps(data).replace("/", r"\/")
    assets.update(["https://images.example/kept.png", "https://images.example/titled.png"])
    return bodies, assets
