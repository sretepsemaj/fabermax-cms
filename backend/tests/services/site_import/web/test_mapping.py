from copy import deepcopy

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Site
from app.services.site_import.web.mapping import build_snapshot
from app.services.site_import.web.proposal import Proposal
from tests.support.payloads.web_import import sample_capture


def test_preview_mapping_preserves_source_and_has_no_database_side_effects(db: Session) -> None:
    capture = sample_capture()
    original = deepcopy(capture)
    snapshot, report = build_snapshot(capture, {}, Proposal(site_name="Example Roofing"))
    assert capture == original
    assert len(snapshot["pages"]["items"]) == 2
    assert not any(p["unmapped_text_blocks"] for p in report["pages"])
    assert db.scalars(select(Site)).all() == []


def test_proposed_metadata_is_separate_from_original() -> None:
    proposal = Proposal.model_validate({"site_name": "Example Roofing", "pages": {
        "/": {"seo_title": "Proposed title", "seo_description": "Proposed description"},
    }})
    snapshot, report = build_snapshot(sample_capture(), {}, proposal)
    assert snapshot["pages"]["items"][0]["seo_title"] == "Proposed title"
    assert report["pages"][0]["before"]["title"] == "Original title"


def test_text_corrections_keep_before_and_after() -> None:
    capture = sample_capture()
    block = next(b for b in capture["pages"][0]["blocks"] if "Original service" in b["text"])
    proposal = Proposal.model_validate({"site_name": "Example Roofing", "pages": {"/": {"corrections": {block["id"]: "Reviewed paragraph."}}}})
    _, report = build_snapshot(capture, {}, proposal)
    change = report["pages"][0]["corrections"][0]
    assert change["before"] == block["text"]
    assert change["after"] == "Reviewed paragraph."


def test_unknown_source_evidence_is_rejected() -> None:
    proposal = Proposal.model_validate({"site_name": "Example Roofing", "pages": {"/": {"evidence": ["/about#missing"]}}})
    with pytest.raises(ValueError, match="unknown source block"):
        build_snapshot(sample_capture(), {}, proposal)


def test_proposal_rejects_outgoing_call_actions() -> None:
    proposal = Proposal.model_validate({"site_name": "Example Roofing", "pages": {"/": {"lead_sections": [{
        "layout": "call_to_action", "variant": "soft", "values": {"action": {
            "label": "Call", "target_type": "external_url", "href": "tel:5555555555",
        }},
    }]}}})
    with pytest.raises(ValueError, match="not a live action"):
        build_snapshot(sample_capture(), {}, proposal)


def test_category_archives_are_not_duplicated_into_proposal() -> None:
    capture = sample_capture()
    archived = deepcopy(capture["pages"][0])
    archived["source_url"] += "category/roofing/"
    capture["pages"].append(archived)
    snapshot, _ = build_snapshot(capture, {}, Proposal(site_name="Example Roofing"))
    assert len(snapshot["pages"]["items"]) == 2
