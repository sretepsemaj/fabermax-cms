from __future__ import annotations


def media_step() -> dict[str, object]:
    return {
        "step": "05",
        "domain_key": "media",
        "page_key": "media",
        "title": "Media",
        "short_description": "Upload and organize images and files used by the site.",
        "prompt_summary": "Step 05 uploads, labels, organizes, and publishes reusable site media.",
        "route": "/admin/media",
        "action_label": "Manage Media",
        "assistant_context": {
            "purpose": "Manage reusable media so pages, templates, and site sections can use the right images and files.",
            "owns": [
                "image uploads and future file uploads",
                "media titles and descriptions",
                "media roles such as hero, profile, inventory, service, team, gallery, or contact images",
                "media collections and categories",
                "media tags and materials",
                "published or draft media status",
                "featured media for public display",
            ],
            "media_types": [
                "Images are active now for hero images, galleries, inventory, page content, and contact visuals.",
                "Documents such as PDFs or downloads can fit this domain later.",
                "Video or audio can fit this domain later if the CMS grows beyond images.",
            ],
            "organization_context": {
                "roles": [
                    "hero image for large page-intro visuals, especially home pages, landing pages, and major section pages",
                    "project image for completed work, examples, case studies, portfolios, galleries, or content-template sections",
                    "inventory image for products, artwork, items for sale, catalog entries, or media-template collections",
                    "profile image for people, team members, artists, owners, about pages, and content-template bio/info sections",
                    "service image for service pages, offering pages, process sections, packages, or content-template business details",
                    "contact image for contact pages, location visuals, studio/shop photos, support visuals, or final call-to-action/contact-template sections",
                ],
                "collections": "A collection is a broad public grouping, such as jewelry, paintings, ceramics, services, team, or gallery.",
                "categories": "A category is a smaller grouping inside a collection, such as necklaces inside jewelry or landscapes inside paintings.",
                "url_note": "When collection, category, and slug are present, media-backed pages can use readable paths like /jewelry/necklaces/example-piece.",
            },
            "why_it_matters": [
                "Images and files need useful labels before pages can use them well.",
                "Media roles help page templates choose the right media.",
                "Media organization depends on the Site Profile vocabulary.",
                "A clear media library keeps page editing easier for non-technical admins.",
            ],
            "what_admin_can_do": [
                "upload images",
                "edit media metadata",
                "assign media roles",
                "organize media into collections and categories",
                "publish media when ready",
            ],
            "next_step_after_save": "Footer",
        },
    }
