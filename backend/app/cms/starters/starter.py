"""What a site starter is: pages made of templates in chosen looks, and a first style guide.

A recipe refers to templates by key and holds no copies, so improving a
template improves every starter that uses it.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RecipeSection:
    layout: str
    variant: str


@dataclass(frozen=True)
class PageRecipe:
    title: str
    path: str
    # A page template: home, content, contact, or media (a gallery, which has no sections).
    template: str
    sections: tuple[RecipeSection, ...] = ()
    in_menu: bool = True


@dataclass(frozen=True)
class SiteStarter:
    # The site profile type it is for (services/site_profile/_site_profile_types.py).
    key: str
    label: str
    pages: tuple[PageRecipe, ...]
    style_guide: str
