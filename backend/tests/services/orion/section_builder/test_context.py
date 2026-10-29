from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.orion.section_builder.context import build_model_input
from app.services.orion.section_builder.request import SectionRequest
from app.services.site_config.style_guide import set_style_guide
from tests.support.payloads.section_builder import PIECE_PATH, seed_piece


def test_the_model_input_holds_the_style_guide_images_and_collections(db: Session) -> None:
    seed_piece(db)
    seed_piece(db, key="green-tagua", category="natural")
    set_style_guide(db, "Generous white space.")
    model_input = build_model_input(db, SectionRequest(request="a feature", image_keys=["blue-tagua"]))
    assert model_input["style_guide"] == "Generous white space."
    assert model_input["content"]["images"][0]["path"] == PIECE_PATH
    assert model_input["collections"] == [{"collection": "necklaces", "pieces": 2, "categories": ["dyed", "natural"]}]


def test_a_change_carries_the_current_section(db: Session) -> None:
    current = {"source": "<section></section>", "css": "", "values": {"title": "Old"}, "tree": []}
    model_input = build_model_input(db, SectionRequest(request="make it wider", current=current))
    assert model_input["task"] == "change_section"
    assert model_input["current"] == {"source": "<section></section>", "css": "", "values": {"title": "Old"}}


def test_images_can_be_picked_by_their_address(db: Session) -> None:
    seed_piece(db)
    model_input = build_model_input(db, SectionRequest(request="a feature", image_paths=[PIECE_PATH]))
    assert model_input["content"]["images"][0]["title"] == "Blue tagua necklace"
