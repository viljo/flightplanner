import json
from math import e
from Units.UnitBase import DisplayEnum, UnitConvertible
import pytest


class TestUnit(UnitConvertible):

    G_AT_GROUND_MS2 = 9.81  # m/s^2

    class Unit(DisplayEnum):
        MS2 = "MS2"
        G = "G"

    _to_base = {
        Unit.MS2: lambda v, c: v,
        Unit.G: lambda v, c: v * TestUnit.G_AT_GROUND_MS2 * TestUnit.calculate_g_factor(c.get("altitude_m", 2.0)),
    }

    _from_base = {
        Unit.MS2: lambda v, c: v,
        Unit.G: lambda v, c: v / TestUnit.G_AT_GROUND_MS2 / TestUnit.calculate_g_factor(c.get("altitude_m", 2.0)),
    }

    @staticmethod
    def calculate_g_factor(altitude_m: float) -> float:
        return 2 * altitude_m


def test_units_base_to_dict():
    unit = TestUnit(10, TestUnit.Unit.MS2)
    assert unit.to_dict() == {"value": 10.0,
                              "unit": "MS2", "context": {}}
    unit2 = TestUnit.from_dict(
        {"value": 10.0, "unit": "MS2"})
    assert unit == unit2


def test_units_base_with_context_to_dict():
    unit = TestUnit(10, TestUnit.Unit.MS2, context={"altitude_m": 1000})
    assert unit.to_dict() == {"value": 10.0,
                              "unit": "MS2", "context": {"altitude_m": 1000}}
    unit2 = TestUnit.from_dict(
        {"value": 10.0, "unit": "MS2", "context": {"altitude_m": 1000}})
    assert unit == unit2


def test_units_base_to_json():
    unit = TestUnit(10, TestUnit.Unit.MS2)
    json_str = unit.to_json()
    assert json.loads(json_str) == {"value": 10.0,
                                    "unit": "MS2", "context": {}}
    unit2 = TestUnit.from_json(json_str)
    assert unit == unit2


def test_units_base_from_ms2_to_g():
    unit = TestUnit(1000, TestUnit.Unit.MS2)
    unit_g = unit.to(TestUnit.Unit.G)
    expected = unit.value / TestUnit.G_AT_GROUND_MS2 / TestUnit.calculate_g_factor(2.0)  # nopep8 # altitude default is 2.0 in context
    assert pytest.approx(unit_g.value, 0.999) == expected
    assert unit_g.unit == TestUnit.Unit.G


def test_units_base_from_ms2_to_g_with_altitude():
    unit = TestUnit(100, TestUnit.Unit.MS2,
                    context={"altitude_m": 1000})
    unit_g = unit.to(TestUnit.Unit.G)
    expected = unit.value / TestUnit.G_AT_GROUND_MS2 / TestUnit.calculate_g_factor(unit.context["altitude_m"])  # nopep8
    assert pytest.approx(unit_g.value, 0.999) == expected
    assert unit_g.unit == TestUnit.Unit.G


def test_units_base_from_g_to_ms2_with_altitude():
    unit = TestUnit(2, TestUnit.Unit.G, context={"altitude_m": 1000})
    unit_ms2 = unit.to(TestUnit.Unit.MS2)
    expected = unit.value * TestUnit.G_AT_GROUND_MS2 * TestUnit.calculate_g_factor(unit.context["altitude_m"])  # nopep8
    assert pytest.approx(unit_ms2.value, 0.999) == expected
    assert unit_ms2.unit == TestUnit.Unit.MS2


def test_units_base_addition():
    unit1 = TestUnit(2, TestUnit.Unit.G, context={"altitude_m": 1000})
    unit2 = TestUnit(3, TestUnit.Unit.G, context={"altitude_m": 1000})
    unit_sum = unit1 + unit2
    expected = (unit1.value + unit2.value) * TestUnit.G_AT_GROUND_MS2 * TestUnit.calculate_g_factor(unit1.context["altitude_m"])  # nopep8
    # altitude default is 2.0 in context
    assert pytest.approx(unit_sum.to(TestUnit.Unit.MS2).value, 0.999) == expected  # nopep8
    assert unit_sum.unit == TestUnit.Unit.G
