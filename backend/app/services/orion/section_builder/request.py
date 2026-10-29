"""What someone asks the section builder for, and what it hands back."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass
class SectionRequest:
    # In the customer's words: "my necklace on the left, the story on the right".
    request: str
    # Words to use, as given; the builder arranges them and invents none.
    copy: str = ""
    # The images to use, by media file key (the script) or by address (the admin's picker).
    image_keys: list[str] = field(default_factory=list)
    image_paths: list[str] = field(default_factory=list)
    # The section being changed (its content: source, css, values), or None for a new one.
    current: dict[str, Any] | None = None


@dataclass
class SectionBuild:
    # built: section is ready to add to a page; refused: it failed the checks twice;
    # unavailable: the model could not be called (off, no key, an error).
    status: Literal["built", "refused", "unavailable"]
    model: str
    section: dict[str, Any] | None = None
    description: str = ""
    tags: list[str] = field(default_factory=list)
    notes: str = ""
    attempts: int = 0
    problems: list[str] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    seconds: float = 0.0
