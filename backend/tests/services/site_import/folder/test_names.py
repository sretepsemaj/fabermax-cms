from __future__ import annotations

import pytest

from app.services.site_import.folder.names import PieceName, piece_name


@pytest.mark.parametrize(("stem", "name"), [
    ("The_Perfect_Aim_of_Fate30x30_1780", PieceName("The Perfect Aim of Fate", "30 × 30 inches")),
    ("Moonlight_4_5x30_380", PieceName("Moonlight", "4.5 × 30 inches")),
    ("EmbersMixedMedia30x54x72-1", PieceName("Embers", "30 × 54 × 72 inches", ("Mixed media",))),
    ("Hope_Dies_Last-42x42-mm", PieceName("Hope Dies Last", "42 × 42 inches", ("Mixed media",))),
    ("Bosque60X30_3_panel_Triptych4780", PieceName("Bosque", "60 × 30 inches", ("3 panel Triptych",))),
    ("Keys_to_Harmony38x12_3_12x12_panels", PieceName("Keys to Harmony", "38 × 12 inches", ("3 12 × 12 panels",))),
    ("Icarus24x24", PieceName("Icarus", "24 × 24 inches")),
])
def test_the_title_keeps_the_artists_words_and_the_size_moves_out(stem: str, name: PieceName) -> None:
    assert piece_name(stem) == name


def test_prices_after_the_size_are_dropped() -> None:
    name = piece_name("Absence_of_Language_9_16x16panels_Grouping_2890_individual_460")
    assert name == PieceName("Absence of Language", None, ("9 panels, each 16 × 16 inches",))


def test_a_mac_slash_and_a_dash_read_as_written() -> None:
    assert piece_name("1954_Miles_US:Mexico_Border42x42MixedMedia3520").title == "1954 Miles US/Mexico Border"
    assert piece_name("The_Way-Camino_de_Santiago9x42_890").title == "The Way – Camino de Santiago"


def test_a_name_without_a_size_is_only_a_title() -> None:
    assert piece_name("large") == PieceName("Large")
