from app.services.site_import.colors.roles import colors_by_role


def test_the_page_words_and_buttons_are_read_by_role() -> None:
    found = colors_by_role("body{background-color:#fffdf8;color:#3a3a3a}.sqs-block-button-element{background-color:#1f4e5f}")

    assert found == {"background": "#fffdf8", "text": "#3a3a3a", "button": "#1f4e5f"}


def test_the_last_rule_wins() -> None:
    assert colors_by_role("body{color:#222}body{color:#444}")["text"] == "#444444"


def test_the_builders_own_parts_are_not_the_sites_colors() -> None:
    found = colors_by_role(".sqs-cookie-banner-v2 button{background-color:#ff00ff}footer .social-icon{background:#3b5998}")

    assert found == {}


def test_a_hue_shown_when_a_link_is_pointed_at_is_not_hidden_by_a_later_gray() -> None:
    found = colors_by_role("body .main-nav a:hover{color:#73c3d3}body .comment-count a:hover{color:#000}")

    assert found["link_hover"] == "#73c3d3"


def test_squarespace_seven_one_names_its_colors() -> None:
    found = colors_by_role(":root{--white-hsl:40,33%,98%;--black-hsl:0,0%,10%;--accent-hsl:16,60%,45%}")

    assert set(found) == {"sqs_white", "sqs_black", "sqs_accent"}
    assert found["sqs_black"] == "#1a1a1a"


def test_the_pages_theme_color_is_kept() -> None:
    assert colors_by_role("", theme_color="#1f4e5f") == {"theme_color": "#1f4e5f"}
