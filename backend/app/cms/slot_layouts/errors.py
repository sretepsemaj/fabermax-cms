from __future__ import annotations


class LayoutError(ValueError):
    """A layout, its CSS or its values break a rule; the message says which."""
