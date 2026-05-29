from __future__ import annotations

from sqlalchemy.orm import Session

from app.api.errors import ApiException
from app.schemas.cms_pages import CmsPageUpdate
from app.schemas.orion import OrionContactProposal, OrionContactSummary
from app.services.cms_pages.commands import update_admin_page_db
from app.services.cms_pages.queries import get_admin_page_by_id_db

ORION_CONTACT_RESOURCE = "admin.orion.pages.contact"


def propose_contact_page_from_summary(
    summary: OrionContactSummary,
    *,
    content: dict[str, object] | None = None,
) -> OrionContactProposal:
    return OrionContactProposal(
        template="contact",
        content=content or {},
        agent_notes=(
            "This proposal is ready for a model-generated contact template JSON "
            "payload. No model call has been made yet."
        ),
        metadata={
            "orion_summary": summary.model_dump(),
            "model_status": summary.model_status,
            "capabilities": summary.capabilities.model_dump(),
        },
    )


def apply_contact_page_proposal(
    db: Session,
    *,
    page_id: int,
    proposal: OrionContactProposal,
) -> dict[str, object]:
    page = get_admin_page_by_id_db(db, page_id)

    if page is None:
        raise ApiException(
            status_code=404,
            resource=ORION_CONTACT_RESOURCE,
            action="apply",
            code="ORION_CONTACT_PAGE_NOT_FOUND",
            message="Contact page not found",
        )

    if page.template != "contact":
        raise ApiException(
            status_code=400,
            resource=ORION_CONTACT_RESOURCE,
            action="apply",
            code="ORION_CONTACT_TEMPLATE_REQUIRED",
            message="Orion contact proposals can only be applied to contact pages",
        )

    payload = CmsPageUpdate(
        title=None,
        path=None,
        template=None,
        published=None,
        show_in_nav=None,
        nav_label=None,
        nav_order=None,
        seo_title=None,
        seo_description=None,
        content=proposal.content,
    )
    return update_admin_page_db(db, page, payload)
