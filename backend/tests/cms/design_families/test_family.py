from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.cms.design_families import GALLERY_ATELIER, DesignFamily
from app.cms.design_families.family import FooterDesign


@pytest.mark.parametrize("field", ["content", "site_name", "logo_media_key", "seo_description"])
def test_footer_design_rejects_customer_content(field: str) -> None:
    with pytest.raises(ValidationError):
        FooterDesign.model_validate({field: "Customer material"})


def test_family_rejects_site_identity() -> None:
    payload = GALLERY_ATELIER.model_dump()
    with pytest.raises(ValidationError):
        DesignFamily.model_validate({**payload, "identity": {"site_name": "Customer"}})


def test_family_rejects_unknown_footer_layout() -> None:
    payload = GALLERY_ATELIER.model_dump()
    payload["footer"]["layout_preset"] = "invented"
    with pytest.raises(ValidationError):
        DesignFamily.model_validate(payload)
