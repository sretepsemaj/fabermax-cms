from __future__ import annotations


def export_step() -> dict[str, object]:
    return {
        "step": "07",
        "domain_key": "export",
        "page_key": "export",
        "title": "Export & Deploy",
        "short_description": "Export the published CMS site as a static deployable artifact.",
        "prompt_summary": "Step 07 snapshots CMS data and media, builds a static site artifact, shapes it into a deployable repo, and prepares for GitHub Pages. GitHub automation comes later after export is deterministic.",
        "route": "/admin/export",
        "action_label": "Open Export",
        "assistant_context": {
            "purpose": "Create a static website artifact from the current published CMS data so the public site can be hosted outside the CMS backend.",
            "owns": [
                "static export planning and preflight",
                "published CMS data snapshot boundaries",
                "static repo output shape",
                "media path preservation for exported assets",
                "future GitHub Pages deployment workflow",
            ],
            "boundary_note": "Deploy does not author site content and should not serve the public website from the CMS backend. GitHub sync and automation are later work after the export artifact is reliable.",
            "why_it_matters": [
                "The CMS remains the authoring system on the VPS.",
                "The exported repo becomes the deployable artifact the client can own.",
                "GitHub Pages can host static HTML, CSS, JS, and assets without running backend code.",
                "A deterministic export pipeline should come before GitHub automation.",
            ],
            "what_admin_can_do": [
                "review export readiness",
                "build a static site artifact once the pipeline exists",
                "prepare a deployable repo for GitHub Pages",
            ],
            "next_step_after_save": "GitHub deploy automation later",
        },
    }
