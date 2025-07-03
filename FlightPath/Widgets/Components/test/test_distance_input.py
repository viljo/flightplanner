import pytest
from qgis.PyQt.QtGui import QDoubleValidator
from Units.Distance import Distance
from FlightPath.Widgets.Components.DistanceInput import DistanceInput


@pytest.fixture
def default_distance_input(qapp):
    return DistanceInput(QDoubleValidator())


def test_distance_input_get_distance(default_distance_input: DistanceInput):
    default_distance_input.distance_input.setText("10")
    default_distance_input.unit_input.setCurrentText(str(Distance.Unit.FEET))
    distance = default_distance_input.get_distance()
    assert distance.value == 10
    assert distance.unit == Distance.Unit.FEET


def test_distance_input_clear(default_distance_input: DistanceInput):
    default_distance_input.distance_input.setText("10")
    default_distance_input.unit_input.setCurrentText(str(Distance.Unit.FEET))
    default_distance_input.clear()
    assert default_distance_input.distance_input.text() == ""
    assert default_distance_input.unit_input.currentText() == str(Distance.Unit.FEET)
    distance = default_distance_input.get_distance()
    assert distance.value == 0
    assert distance.unit == Distance.Unit.FEET


def test_distance_input_set_distance(default_distance_input: DistanceInput):
    distance = Distance(10, Distance.Unit.FEET)
    default_distance_input.set_distance(distance)
    assert default_distance_input.distance_input.text() == "10.00"
    assert default_distance_input.unit_input.currentText() == str(Distance.Unit.FEET)
    assert default_distance_input.get_distance() == distance


def test_distance_set_enabled_false_sets_inputs_enabled_to_false(default_distance_input: DistanceInput):
    default_distance_input.set_enabled(False)
    assert not default_distance_input.distance_input.isEnabled()
    assert not default_distance_input.unit_input.isEnabled()
