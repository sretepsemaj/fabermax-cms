from pathlib import Path

import pytest

from app.services.site_demos.roofing.build import build_demo


def test_build_refuses_to_replace_existing_output(tmp_path: Path) -> None:
    marker = tmp_path / "keep.txt"
    marker.write_text("existing work")
    with pytest.raises(ValueError, match="must be empty"):
        build_demo(tmp_path)
    assert marker.read_text() == "existing work"


@pytest.mark.parametrize("port", [0, 80, 65536])
def test_build_rejects_invalid_local_port(tmp_path: Path, port: int) -> None:
    with pytest.raises(ValueError, match="local port"):
        build_demo(tmp_path, port=port)
    assert list(tmp_path.iterdir()) == []
