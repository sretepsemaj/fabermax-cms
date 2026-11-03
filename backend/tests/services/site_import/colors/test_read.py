from app.services.site_import.colors.read import read_old_site_colors
from app.services.site_import.fetch import ImportFetchError
from tests.support.helpers.site_import import BASE, FixtureFetcher


class _NoStylesheets(FixtureFetcher):
    def get_text(self, url: str) -> str:
        raise ImportFetchError("404")


def test_the_home_pages_own_stylesheet_and_styles_are_read() -> None:
    fetcher = FixtureFetcher()

    found, notes = read_old_site_colors(BASE, fetcher, fetcher)

    assert found["background"] == "#fffdf8"
    assert found["button"] == "#1f4e5f"
    assert found["link_hover"] == "#b5572e"
    assert found["footer"] == "#14262d"
    assert found["theme_color"] == "#1f4e5f"
    assert notes == []


def test_a_builders_shared_stylesheets_are_not_fetched() -> None:
    fetcher = FixtureFetcher()

    read_old_site_colors(BASE, fetcher, fetcher)

    assert not any("assets.squarespace.com" in url for url in fetcher.requested)


def test_a_stylesheet_that_cannot_be_read_is_a_note() -> None:
    found, notes = read_old_site_colors(BASE, FixtureFetcher(), _NoStylesheets())

    assert found["footer"] == "#14262d"
    assert notes == ["Stylesheet not read: 404"]
