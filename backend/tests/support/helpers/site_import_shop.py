"""Synthetic shop and doorway data. No production address or network reads."""

import hashlib
import io
import json
from urllib.parse import urlsplit

from PIL import Image

from app.services.site_import.fetch import ImportFetchError
from tests.support.helpers.site_import import BASE

SHOPS = [
    ("/earrings", "Earrings"),
    ("/necklaces", "Necklaces"),
    ("/bracelets-1", "Bracelets"),
    ("/tagua-line", "Tagua Line"),
]
GALLERIES = ["/latest", *[p for p, _ in SHOPS]]
OUTSIDE = "https://www.estate.example"
BANNER = " - CODE: Synthetic—19 to apply 30% discount at checkout."
CAPTIONS = ["Clouds, 21 x 29 inches, Pastel", "From Taos, 22 x 30 inches, Pastel"]


def wrapper(kind, content, number):
    return f'<div id="block-{number}" class="sqs-block sqs-block-{kind} sqs-block-website-component"><div class="sqs-block-content">{content}</div></div>'


def source():
    home = "".join(
        [
            wrapper(
                "html",
                '<p>JOYCE ROBINS JEWELRY<br><a href="/latest">PLEASE CLICK HERE</a></p>',
                1,
            ),
            wrapper(
                "image",
                '<figure><a href="http://www.studio.example/latest"><img src="https://images.example/doorway-1.png" alt="Multi_Colr_Necklace_002.JPG"></a></figure>',
                2,
            ),
            wrapper(
                "html",
                f'<p>MARY SILVERWOOD ESTATE<br><a href="{OUTSIDE}">Please Click Here</a></p>',
                3,
            ),
            wrapper(
                "image",
                '<figure><img src="https://images.example/doorway-2.png"></figure>',
                4,
            ),
            wrapper("html", "<p>" + CAPTIONS[0] + "</p>", 5),
            wrapper(
                "image",
                '<figure><img src="https://images.example/doorway-3.png"></figure>',
                6,
            ),
            wrapper("html", "<p>" + CAPTIONS[1] + "</p>", 7),
        ]
    )

    def page(path, title, kind="page", body="", items=None, description=""):
        return {
            "website": {"siteTitle": "Synthetic Jewelry Studio"},
            "collection": {
                "title": title,
                "typeName": kind,
                "fullUrl": path,
                "description": description,
            },
            "mainContent": body,
            "items": items or [],
        }

    definitions = {
        "/": page("/", "Home", body=home),
        "/thanks": page(
            "/thanks", "Thanks", body=home.replace("block-", "alias-block-")
        ),
        "/about": page("/about", "About", body="<p>A distinct studio story.</p>"),
        "/empty": page("/empty", "Empty"),
    }
    assets = {f"https://images.example/doorway-{i}.png" for i in range(1, 4)}
    latest = []
    expected = []
    for i in range(9):
        image = f"https://images.example/latest-{i}.png"
        assets.add(image)
        latest.append(
            {
                "id": f"latest-{i}",
                "title": "",
                "altText": "A source alt" if i == 0 else "",
                "assetUrl": image,
                "fullUrl": f"/latest/old-{i}",
            }
        )
        expected.append(
            {
                "category": "latest",
                "order": i,
                "title": f"Welcome, picture {i + 1}",
                "price": None,
                "size": None,
                "description": "",
                "source": f"/latest/old-{i}",
                "image": image,
            }
        )
    definitions["/latest"] = page("/latest", "Welcome", "gallery", items=latest)
    endings = [
        (" - 3 inches", "3 inches"),
        (" – 2.5 INCH", "2.5 INCH"),
        (" — 1 inch", "1 inch"),
    ]
    for group, (path, title) in enumerate(SHOPS):
        items = []
        for i in range(3):
            bare = f"{title} study {3 - i}"
            suffix, size = endings[i]
            original = bare + suffix
            if i == 1 and group < 3:
                original, bare, size = "", f"{title}, picture 2", None
            if group == 1 and i == 2:
                original, bare, size = "Circle - 2 cm", "Circle - 2 cm", None
            price = (
                None
                if group == 3
                else (
                    "0.00" if group == 1 and i == 2 else ["125.00", "39.50", "42.00"][i]
                )
            )
            content = (
                {"priceCents": 0}
                if group == 3
                else {
                    "variants": [
                        {
                            "priceMoney": {"value": price, "currency": "USD"},
                            "qtyInStock": 0 if i == 0 else 3,
                            "unlimited": False,
                        }
                    ]
                }
            )
            image = f"https://images.example/product-{group}-{i}.png"
            assets.add(image)
            old = f"{path}/old-product-{i}"
            body = f"<p>Hand formed bead &amp; silver {group}-{i}.</p><p>Second paragraph {group}-{i}.</p>"
            items.append(
                {
                    "id": f"product-{group}-{i}",
                    "title": original,
                    "fullUrl": BASE + old if group == 0 and i == 0 else old,
                    "displayIndex": i,
                    "body": body,
                    "structuredContent": content,
                    "items": [{"assetUrl": image, "altText": "Source product photo"}],
                }
            )
            expected.append(
                {
                    "category": "bracelets" if path == "/bracelets-1" else path[1:],
                    "order": i,
                    "title": bare,
                    "price": price if price and float(price) > 0 else None,
                    "size": size,
                    "description": f"Hand formed bead & silver {group}-{i}.\n\nSecond paragraph {group}-{i}.",
                    "source": old,
                    "image": image,
                }
            )
        definitions[path] = page(
            path,
            title + BANNER,
            "products",
            items=items,
            description="<p>" + title + BANNER + "</p>",
        )
    nav = [("/about", "About"), ("/latest", "Latest"), *SHOPS]
    bodies = {
        "/": '<header><nav class="main-nav">'
        + "".join(f'<a href="{p}">{label}</a>' for p, label in nav)
        + "</nav></header>"
    }
    all_paths = list(definitions)
    for path, data in definitions.items():
        bodies[path + "?format=json"] = json.dumps(data)
        all_paths.extend(urlsplit(item["fullUrl"]).path for item in data["items"])
    bodies["/sitemap.xml"] = (
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{BASE}{p}</loc></url>" for p in all_paths)
        + "</urlset>"
    )
    return bodies, assets, expected


def pixels(url):
    colour = tuple(hashlib.sha256(url.encode()).digest()[:3])
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), colour).save(buffer, format="PNG")
    return buffer.getvalue(), colour


class ShopFetcher:
    def __init__(self, bodies, assets):
        self.bodies, self.assets, self.files = bodies, assets, []

    def get_text(self, url):
        key = url.removeprefix(BASE)
        if key not in self.bodies:
            raise ImportFetchError("No synthetic page: " + url)
        return self.bodies[key]

    def get_file(self, url, *, max_bytes=0):
        self.files.append(url)
        url = url.split("?", 1)[0]
        if url not in self.assets:
            raise ImportFetchError("No synthetic asset: " + url)
        return pixels(url)[0], "image/png"


def save(folder, bodies, assets):
    raw = folder / "raw"
    raw.mkdir(parents=True)
    for path, body in bodies.items():
        url = BASE + path
        (raw / (hashlib.sha256(url.encode()).hexdigest()[:16] + ".txt")).write_text(
            url + "\n" + body
        )
    (folder / "plan.json").write_text(json.dumps({"source_url": BASE}))
    pictures = folder / "pictures"
    pictures.mkdir()
    entries = []
    for n, url in enumerate(sorted(assets)):
        name = f"fixture-{n}.png"
        (pictures / name).write_bytes(pixels(url)[0])
        entries.append({"source": url, "file": name})
    (pictures / "manifest.json").write_text(json.dumps({"downloaded": entries}))
