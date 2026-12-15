import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import converters  # noqa: E402


def test_length():
    assert converters.convert(100, "cm", "m")["result"] == 1.0
    assert converters.convert(1, "km", "m")["result"] == 1000.0
    assert converters.convert(12, "in", "cm")["result"] == 30.48


def test_weight():
    assert converters.convert(1000, "g", "kg")["result"] == 1.0
    assert converters.convert(1, "lb", "kg")["result"] == 0.453592


def test_temperature():
    assert converters.convert(100, "c", "f")["result"] == 212.0
    assert converters.convert(32, "f", "c")["result"] == 0.0
    assert converters.convert(0, "c", "k")["result"] == 273.15
    assert converters.convert(273.15, "k", "c")["result"] == 0.0


def test_same_unit():
    assert converters.convert(5, "m", "m")["result"] == 5.0


def test_cross_category_rejected():
    assert "error" in converters.convert(1, "kg", "m")
    assert "error" in converters.convert(1, "c", "kg")


def test_unsupported():
    assert "error" in converters.convert(1, "xxx", "m")


def test_units():
    assert "cm" in converters.units("length")["units"]
    assert "kg" in converters.units("weight")["units"]
    assert "f" in converters.units("temperature")["units"]
    try:
        converters.units("bogus")
        assert False
    except converters.ConvertError:
        pass
