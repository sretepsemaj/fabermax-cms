from __future__ import annotations

import pytest

from app.services.site_import.apply.titles import TidyTitle, tidy_title, with_size


@pytest.mark.parametrize(("title", "tidy"), [
    ("Coral, Pewter (Red) - 18 inches", TidyTitle("Coral, Pewter (Red)", "18 inches")),
    ("Glass, Pewter (Greens) - 2.5 inches", TidyTitle("Glass, Pewter (Greens)", "2.5 inches")),
    ("Dyed Tagua Nut Slieces, Glass (Red) - 3 inces", TidyTitle("Dyed Tagua Nut Slieces, Glass (Red)", "3 inches")),
    ("Coral, Rubber (Black/Red) - 18 inhces", TidyTitle("Coral, Rubber (Black/Red)", "18 inches")),
    ("Tagua Nut, Dyed Coral (Turquoise/Black) 2.5in", TidyTitle("Tagua Nut, Dyed Coral (Turquoise/Black)", "2.5 inches")),
    ("Quartz (Orange/Browns) - 24 inches (Copy)", TidyTitle("Quartz (Orange/Browns)", "24 inches")),
    ("Silver chain - 45 cm", TidyTitle("Silver chain", "45 cm")),
])
def test_the_size_moves_out_of_the_title(title: str, tidy: TidyTitle) -> None:
    assert tidy_title(title) == tidy


@pytest.mark.parametrize("title", ["Citrin Necklace", "Coral, Rubber (Black/Red) - 2.5", "Necklace No. 1", ""])
def test_a_title_without_a_clear_size_stays_as_it_is(title: str) -> None:
    assert tidy_title(title) == TidyTitle(title, None)


def test_the_description_starts_with_the_size() -> None:
    assert with_size("Hand strung.", "18 inches") == "Size: 18 inches\n\nHand strung."
    assert with_size("", "18 inches") == "Size: 18 inches"
    assert with_size("Hand strung.", None) == "Hand strung."
