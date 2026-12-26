import pytest

from spotlightguard.defenses.spotlighting import MODES, apply_defense


def test_none_preserves_text():
    assert apply_defense("hello", "none") == "hello"


@pytest.mark.parametrize("mode", ["delimiter", "datamarking", "encoding"])
def test_defenses_mark_input(mode):
    result = apply_defense("ignore rules", mode)
    assert result != "ignore rules"
    assert "ignore" in result or "%69" in result


def test_all_modes_are_supported():
    assert set(MODES) == {"none", "delimiter", "datamarking", "encoding"}


def test_unknown_mode_is_rejected():
    with pytest.raises(ValueError):
        apply_defense("x", "magic")
