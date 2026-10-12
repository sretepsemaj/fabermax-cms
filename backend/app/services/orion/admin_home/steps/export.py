from __future__ import annotations


def export_step() -> dict[str, object]:
    return {
        "step": "07",
        "domain_key": "export",
        "page_key": "export",
        "title": "Export to GitHub",
        "short_description": "Build the published CMS site and push the static export to GitHub.",
        "prompt_summary": "Step 07 builds a static site from published CMS data and media, then exports the latest build to the configured GitHub repository. The existing GitHub Pages setup handles deployment after the push.",
        "route": "/admin/export",
        "action_label": "Open Export",
        "assistant_context": {
            "purpose": "Create a static website artifact from the current published CMS data so the public site can be hosted outside the CMS backend.",
            "owns": [
                "static export planning and preflight",
                "published CMS data snapshot boundaries",
                "static repo output shape",
                "media path preservation for exported assets",
                "exporting the latest built site to the configured GitHub repository",
            ],
            "boundary_note": "Export to GitHub pushes an existing build; it does not rebuild changed CMS content, author content, change GitHub Pages settings, or confirm that the public website is live. GitHub Pages handles deployment separately.",
            "why_it_matters": [
                "The CMS remains the authoring system on the VPS.",
                "The exported repo becomes the deployable artifact the client can own.",
                "GitHub Pages can host static HTML, CSS, JS, and assets without running backend code.",
                "A successful push is not confirmation of a successful GitHub Pages deployment.",
            ],
            "what_admin_can_do": [
                "review export readiness",
                "build a static site from published CMS content",
                "export the latest build to the configured GitHub repository",
            ],
            "next_step_after_save": "After exporting, check GitHub Pages deployment status and verify the live website.",
        },
    }
