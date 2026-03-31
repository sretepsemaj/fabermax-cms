from __future__ import annotations

from typing import Literal, TypedDict


class PageTemplateFieldOption(TypedDict, total=False):
    value: str
    label: str
    ui: str


class PageTemplateField(TypedDict, total=False):
    name: str
    label: str
    input: Literal["text", "textarea", "email", "select"]
    description: str
    default: str
    placeholder: str
    rows: int
    options: list[PageTemplateFieldOption]
    ui: str


class PageTemplateMetadata(TypedDict):
    value: str
    label: str
    description: str
    structured_fields: list[PageTemplateField]


PAGE_TEMPLATES: list[PageTemplateMetadata] = [
    {
        "value": "about",
        "label": "About",
        "description": "Structured content fields for the about page.",
        "structured_fields": [
            {
                "name": "heading",
                "label": "Heading",
                "input": "text",
                "placeholder": "About us",
            },
            {
                "name": "body",
                "label": "Body",
                "input": "textarea",
                "placeholder": "Tell the story of this page.",
                "rows": 6,
            },
        ],
    },
    {
        "value": "contact",
        "label": "Contact",
        "description": "Structured content fields for the contact page.",
        "structured_fields": [
            {
                "name": "heading",
                "label": "Heading",
                "input": "text",
                "placeholder": "Contact us",
            },
            {
                "name": "body",
                "label": "Body",
                "input": "textarea",
                "placeholder": "Share contact details or intro text.",
                "rows": 6,
            },
            {
                "name": "email",
                "label": "Email",
                "input": "email",
                "placeholder": "hello@example.com",
            },
            {
                "name": "phone",
                "label": "Phone",
                "input": "text",
                "placeholder": "(555) 555-5555",
            },
            {
                "name": "address",
                "label": "Address",
                "input": "textarea",
                "placeholder": "123 Main St\nAustin, TX",
                "rows": 4,
            },
        ],
    },
    {
        "value": "story",
        "label": "Story",
        "description": "Structured content fields for the story page.",
        "structured_fields": [
            {
                "name": "heading",
                "label": "Heading",
                "input": "text",
                "placeholder": "Our story",
            },
            {
                "name": "body",
                "label": "Body",
                "input": "textarea",
                "placeholder": "Share the full story for this page.",
                "rows": 6,
            },
        ],
    },
    {
        "value": "content",
        "label": "Content",
        "description": "Flexible content page with a heading, body, optional image reference, and simple layout variants.",
        "structured_fields": [
            {
                "name": "layout_variant",
                "label": "Layout variant",
                "input": "select",
                "description": "Controls whether the page content is centered text-only or paired with an image on the left or right.",
                "default": "centered",
                "ui": "layout-card",
                "options": [
                    {
                    "value": "centered",
                    "label": "Centered",
                    "ui": "layout-card"
                    },
                    {
                    "value": "image-left",
                    "label": "Image Left",
                    "ui": "layout-card"
                    },
                    {
                    "value": "image-right",
                    "label": "Image Right",
                    "ui": "layout-card"
                    }   
                ],
            },
            {
                "name": "heading",
                "label": "Heading",
                "input": "text",
                "description": "The main heading displayed at the top of the page.",
                "placeholder": "Page heading",
            },
            {
                "name": "body",
                "label": "Body",
                "input": "textarea",
                "description": "The main page copy. Keep it concise and scannable.",
                "placeholder": "Write the main content for this page.",
                "rows": 8,
            },
            {
                "name": "image_path",
                "label": "Image ID",
                "input": "text",
                "description": "Optional. Select an image to display for layouts that include media.",
                "placeholder": "Optional image id for later image lookup",
            },
        ],
    },
    {
        "value": "photos",
        "label": "Photos",
        "description": "Template for the photos page without structured content fields.",
        "structured_fields": [],
    },
    {
        "value": "custom",
        "label": "Custom",
        "description": "Template for custom pages without structured content fields.",
        "structured_fields": [],
    },
]


def get_template(template: str) -> PageTemplateMetadata | None:
    normalized = str(template or "").strip().lower()
    for metadata in PAGE_TEMPLATES:
        if metadata["value"] == normalized:
            return metadata
    return None


def is_structured_template(template: str) -> bool:
    metadata = get_template(template)
    return bool(metadata and metadata["structured_fields"])


def list_templates() -> list[PageTemplateMetadata]:
    return PAGE_TEMPLATES.copy()