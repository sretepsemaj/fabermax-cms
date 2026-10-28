from __future__ import annotations

from sqlalchemy import JSON, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import SiteOwnedMixin, TimestampMixin


class MenuChange(Base, SiteOwnedMixin, TimestampMixin):
    """One change to a site's menu, kept so it can be undone in one step."""

    __tablename__ = "menu_changes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # What was done: group, ungroup, move, parent, visibility or rename.
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    # Every page's place in the menu before the change: id, show_in_nav,
    # nav_order, nav_parent_id and nav_label.
    before_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    # A page the change made (a group's page), removed again on undo. No
    # foreign key: the page may since have been deleted by hand.
    created_page_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
