import pytest
from pydantic import ValidationError

from app.schemas.page_content import ContactPageContent, ContentPageContent
from tests.support.payloads.cms_pages import sections_content


@pytest.mark.parametrize("model", [ContentPageContent, ContactPageContent])
def test_picture_split_is_optional_but_not_nullable(model):
    content = sections_content()
    assert "picture_split" not in model.model_validate(content).model_dump(by_alias=True)
    for value in ("half", "picture_larger"):
        assert model.model_validate({**content, "picture_split": value}).model_dump()["picture_split"] == value
    for bad in (None, True, 1, [], {}, "", "HALF", "half "):
        with pytest.raises(ValidationError):
            model.model_validate({**content, "picture_split": bad})
