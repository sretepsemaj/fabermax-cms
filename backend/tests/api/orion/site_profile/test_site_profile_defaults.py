from app.models.site_profile import SiteProfile
from app.services.site_profile._defaults import default_general_website_profile


def test_site_profile_model_defaults_are_neutral_general_website() -> None:
    assert SiteProfile.profile_key.default is not None
    assert SiteProfile.label.default is not None
    assert SiteProfile.description.default is not None

    assert SiteProfile.profile_key.default.arg == "general_website"
    assert SiteProfile.label.default.arg == "General Website"
    assert SiteProfile.description.default.arg == "General website setup."


def test_default_general_website_profile_matches_step_01_launch_shape() -> None:
    profile = default_general_website_profile()

    assert profile["profile_key"] == "general_website"
    assert profile["label"] == "General Website"
    assert profile["description"] == "General website setup."
    assert profile["enabled_templates"] == ["home", "content", "images", "contact"]
    assert [page["title"] for page in profile["default_pages"]] == ["Home", "About", "Contact"]