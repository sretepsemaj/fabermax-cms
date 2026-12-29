import pytest

from app.services.site_import.squarespace.reader import site_base_url
from tests.support.helpers.site_import import BASE


@pytest.mark.parametrize(
    "address", ["studio.example", "https://studio.example/", "https://Studio.example/about", "  studio.example  "]
)
def test_site_base_url_accepts_what_people_paste(address: str) -> None:
    assert site_base_url(address) == BASE


def test_site_base_url_refuses_what_is_not_a_website() -> None:
    with pytest.raises(ValueError):
        site_base_url("ftp://studio.example")
