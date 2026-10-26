from __future__ import annotations

from typing import Literal

# Vocabularies shared by the header and the footer, the two parts of the
# site shell around every page.

ContentWidth = Literal[
    "site",
    "wide",
    "full",
]

TextDirection = Literal[
    "ltr",
    "rtl",
]

BorderThickness = Literal[
    "none",
    "thin",
    "medium",
    "thick",
]
