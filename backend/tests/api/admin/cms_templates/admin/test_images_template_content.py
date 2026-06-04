from __future__ import annotations

from app.cms.templates.images import get_default_content, normalize_content


def assert_images_content_contract(content: dict) -> None:
    assert set(content.keys()) == {
        "heading",
        "intro",
        "source",
        "display",
        "sort",
        "limit",
    }
    assert set(content["source"].keys()) == {
        "mode",
        "media_role",
        "collection",
        "category",
        "featured",
    }
    assert set(content["display"].keys()) == {
        "layout",
        "columns",
        "show_filters",
        "show_title",
        "show_description",
        "show_price",
    }


def main() -> None:
    defaults = get_default_content()
    assert_images_content_contract(defaults)
    assert defaults["source"]["mode"] == "all"
    assert defaults["source"]["media_role"] == "gallery_image"
    assert defaults["display"]["layout"] == "grid"
    assert defaults["sort"] == "sort_order"
    assert defaults["limit"] == 24

    normalized = normalize_content(
        {
            "heading": "Gallery",
            "intro": "Selected work",
            "source": {
                "mode": "collection",
                "media_role": "gallery_image",
                "collection": "paintings",
                "category": "portraits",
                "featured": "true",
            },
            "display": {
                "layout": "masonry",
                "columns": "4",
                "show_filters": "false",
                "show_title": "true",
                "show_description": "yes",
                "show_price": "on",
            },
            "sort": "title",
            "limit": "12",
        }
    )
    assert_images_content_contract(normalized)
    assert normalized["heading"] == "Gallery"
    assert normalized["source"]["mode"] == "collection"
    assert normalized["source"]["collection"] == "paintings"
    assert normalized["source"]["featured"] is True
    assert normalized["display"]["layout"] == "masonry"
    assert normalized["display"]["columns"] == 4
    assert normalized["display"]["show_filters"] is False
    assert normalized["display"]["show_description"] is True
    assert normalized["sort"] == "title"
    assert normalized["limit"] == 12

    fallback = normalize_content(
        {
            "source": {"mode": "bad", "media_role": ""},
            "display": {"layout": "bad", "columns": 999},
            "sort": "bad",
            "limit": -1,
        }
    )
    assert_images_content_contract(fallback)
    assert fallback["source"]["mode"] == "all"
    assert fallback["source"]["media_role"] == "gallery_image"
    assert fallback["display"]["layout"] == "grid"
    assert fallback["display"]["columns"] == 4
    assert fallback["sort"] == "sort_order"
    assert fallback["limit"] == 1

    print("AGENT CHECK: images template content has stable default JSON")
    print("AGENT CHECK: images template content normalizes unsafe values")


if __name__ == "__main__":
    main()
