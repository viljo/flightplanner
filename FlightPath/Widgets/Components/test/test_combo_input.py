import pytest
from enum import Enum
from FlightPath.Widgets.Components.ComboInputs.ComboInput import ComboInput


class TestUnit:
    class Unit(Enum):
        UNIT_A = 1
        UNIT_B = 2

    def __init__(self, value: float, unit: 'TestUnit.Unit'):
        self.value = value
        self.unit = unit


class TestUnit_with_no_from_base(TestUnit):
    _to_base = {
        TestUnit.Unit.UNIT_A: lambda v, c: v,
        TestUnit.Unit.UNIT_B: lambda v, c: v * 2,
    }

    def __init__(self, value: float, unit: TestUnit.Unit):
        super().__init__(value, unit)


class TestUnit_with_no_to_base(TestUnit):
    _from_base = {
        TestUnit.Unit.UNIT_A: lambda v, c: v,
        TestUnit.Unit.UNIT_B: lambda v, c: v / 2,
    }

    def __init__(self, value: float, unit: TestUnit.Unit):
        super().__init__(value, unit)


def test_combo_input_invalid_type_raises_assertion():

    with pytest.raises(AssertionError):
        ComboInput(TestUnit)  # type: ignore


def test_combo_input_type_without_from_base_raises_assertion():
    with pytest.raises(AssertionError):
        ComboInput(TestUnit_with_no_from_base)  # type: ignore


def test_combo_input_type_without_to_base_raises_assertion():

    with pytest.raises(AssertionError):
        ComboInput(TestUnit_with_no_to_base)  # type: ignore
