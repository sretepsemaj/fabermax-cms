from __future__ import annotations

from app.schemas.orion import (
    OrionContactBlockCapability,
    OrionContactCapabilities,
    OrionContactSummary,
)


def get_contact_page_capabilities() -> OrionContactCapabilities:
    return OrionContactCapabilities(
        task="contact_page_content",
        goal=(
            "Create contact page content JSON using only the allowed contact "
            "blocks and layout variants."
        ),
        template="contact",
        summary_shape={
            "template": "contact",
            "admin_message": "string",
            "page_id": "integer | null",
            "model_status": "string",
            "model_input": {},
            "missing_fields": ["string"],
        },
        proposal_shape={
            "template": "contact",
            "content": {
                "show_page_header": "boolean",
                "page_header": {
                    "eyebrow": "string",
                    "heading": "string",
                    "intro": "string",
                },
                "sections": [
                    {
                        "type": "contact_intro | contact_details | contact_form",
                        "layout_variant": "left | center | right",
                    }
                ],
            },
            "agent_notes": "string",
            "metadata": {},
        },
        allowed_blocks=[
            OrionContactBlockCapability(
                type="contact_intro",
                purpose="Short introductory copy before the contact options.",
                fields=["layout_variant", "eyebrow", "heading", "body"],
                required_fields=[],
            ),
            OrionContactBlockCapability(
                type="contact_details",
                purpose="Contact information such as email, phone, and location.",
                fields=["layout_variant", "email", "phone", "location"],
                required_fields=[],
            ),
            OrionContactBlockCapability(
                type="contact_form",
                purpose="Simple inquiry form section for visitor messages.",
                fields=["layout_variant", "heading", "body", "submit_label"],
                required_fields=[],
            ),
        ],
        layout_variants=["left", "center", "right"],
        required_blocks=["contact_details"],
        max_sections=3,
        model_instruction=(
            "Return contact template content JSON only. Use only allowed block "
            "types, allowed fields, and allowed layout variants. Do not invent "
            "schema keys. Include contact_details unless it is truly impossible."
        ),
    )


def summarize_contact_page_context(
    *,
    message: str,
    page_id: int | None = None,
    current_content: dict[str, object] | None = None,
) -> OrionContactSummary:
    capabilities = get_contact_page_capabilities()

    return OrionContactSummary(
        template="contact",
        admin_message=message.strip(),
        page_id=page_id,
        capabilities=capabilities,
        model_status="not_configured",
        model_input={
            "task": capabilities.task,
            "goal": capabilities.goal,
            "template": capabilities.template,
            "admin_message": message.strip(),
            "current_content": current_content or {},
            "capabilities": capabilities.model_dump(),
        },
        missing_fields=[],
    )
