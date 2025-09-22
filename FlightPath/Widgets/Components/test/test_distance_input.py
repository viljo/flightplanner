import math
import pytest
from qgis.PyQt.QtGui import QDoubleValidator
from Units.Distance import Distance
from FlightPath.Widgets.Components.ComboInputs.DistanceInput import DistanceInput


@pytest.fixture
def default_distance_input(qapp):
    return DistanceInput()


def test_distance_input_get_distance(default_distance_input: DistanceInput):
    default_distance_input.unit_input.setCurrentIndex(Distance.Unit.FT.index())
    default_distance_input.value_input.setText("10")
    distance = default_distance_input.get_distance()
    assert distance.value == 10
    assert distance.unit == Distance.Unit.FT


def test_distance_input_clear(default_distance_input: DistanceInput):
    default_distance_input.value_input.setText("10")
    default_distance_input.unit_input.setCurrentText(str(Distance.Unit.M))
    default_distance_input.clear()
    assert default_distance_input.value_input.text() == "0"
    assert default_distance_input.unit_input.currentText() == str(Distance.Unit.M)
    distance = default_distance_input.get_distance()
    assert distance.value == 0
    assert distance.unit == Distance.Unit.M


def test_distance_input_set_distance(default_distance_input: DistanceInput):
    distance = Distance(10, Distance.Unit.FT)
    default_distance_input.set_value(distance)
    assert default_distance_input.value_input.text() == "10.00"
    assert default_distance_input.unit_input.currentText() == str(Distance.Unit.FT)
    assert default_distance_input.get_distance() == distance


def test_distance_set_enabled_false_sets_inputs_enabled_to_false(default_distance_input: DistanceInput):
    default_distance_input.set_enabled(False)
    assert not default_distance_input.value_input.isEnabled()
    assert not default_distance_input.unit_input.isEnabled()


def test_distance_unit_selection_change_updates_text_input(default_distance_input: DistanceInput):
    distance = Distance(20, Distance.Unit.FT)
    default_distance_input.unit_input.setCurrentIndex(
        Distance.Unit.index(Distance.Unit.FT)
    )
    default_distance_input.value_input.setText("20.00")
    assert default_distance_input.get_value() == distance

    default_distance_input.unit_input.setCurrentIndex(
        Distance.Unit.index(Distance.Unit.M)
    )
    expected = default_distance_input.format_float_with_precision(distance.value*Distance.M_PER_FT)  # nopep8
    assert default_distance_input.value_input.text() == expected


def test_distance_unit_selection_change_updates_distance_value(default_distance_input: DistanceInput):
    distance = Distance(20, Distance.Unit.FT)
    default_distance_input.unit_input.setCurrentIndex(
        Distance.Unit.index(Distance.Unit.FT)
    )
    default_distance_input.value_input.setText("20.00")
    assert default_distance_input.get_value() == distance

    default_distance_input.unit_input.setCurrentIndex(
        Distance.Unit.index(Distance.Unit.M)
    )
    assert default_distance_input.get_value() == distance

    expected = default_distance_input.format_float_with_precision(distance.value*Distance.M_PER_FT)  # nopep8
    assert default_distance_input.value_input.text() == expected
