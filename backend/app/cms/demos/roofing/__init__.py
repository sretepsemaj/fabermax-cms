"""Fictional content fixtures. No real source website content or assets."""
from .common import GUIDE_PATH, DemoPage
from .guide import GUIDE
from .home import HOME
from .projects import PROJECTS
from .repair import REPAIR
from .supporting import ABOUT, CONTACT, SERVICES

PAGES: dict[str, DemoPage] = {
    "/": HOME, "/services": SERVICES, "/services/roof-repair": REPAIR,
    "/projects": PROJECTS, "/about": ABOUT, GUIDE_PATH: GUIDE, "/contact": CONTACT,
}

__all__ = ["PAGES"]
