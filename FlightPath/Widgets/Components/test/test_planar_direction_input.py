import math
import pytest
from qgis.PyQt.QtTest import QSignalSpy
from FlightPath.Widgets.Components.PlanarDirectionInput import PlanarDirectionInput
from FlightPath.FlightEvent import FlightEvent
from math import pi


@pytest.fixture
def planar_direction_input(qapp):
    """Create an ElevationDirectionInput widget for testing."""
    return PlanarDirectionInput()


def formatted_value(angle: float) -> float:
    """Format an angle for comparison."""
    return float(f"{math.degrees(angle):1.2f}")


def test_default_values(planar_direction_input):
    """Test the default values of the ElevationDirectionInput widget."""
    assert planar_direction_input.direction() == (0, FlightEvent.Direction.NONE)


def test_set_input_sets_fields(planar_direction_input):
    """Test setting the input value and direction of the ElevationDirectionInput widget."""
    planar_direction_input.set_input(pi/4, 0, FlightEvent.Direction.LEFT, FlightEvent.TurnType.BANK)
    value, direction = planar_direction_input.direction()
    assert math.isclose(value, formatted_value(pi/4))
    assert direction == FlightEvent.Direction.LEFT


def test_selectionChanged_is_emitted_after_direction_is_set(planar_direction_input):
    """Test that the selectionChanged signal is emitted after the direction is set."""
    selection_changed_spy = QSignalSpy(
        planar_direction_input.selectionChanged)
    planar_direction_input.set_input(100, 0, FlightEvent.Direction.RIGHT, FlightEvent.TurnType.BANK)
    assert len(selection_changed_spy) == 1
    assert selection_changed_spy[0][0] == FlightEvent.Direction.RIGHT
    selection_changed_spy = QSignalSpy(
        planar_direction_input.selectionChanged)
    planar_direction_input.set_input(0, 100, FlightEvent.Direction.RIGHT, FlightEvent.TurnType.COURSE)
    assert len(selection_changed_spy) == 1
    assert selection_changed_spy[0][0] == FlightEvent.Direction.RIGHT


def test_calling_clear_resets_the_state_of_the_widget_to_its_default_state(planar_direction_input):
    """Test that calling clear resets the state of the widget to its default state."""
    planar_direction_input.set_input(10, 0, FlightEvent.Direction.LEFT, FlightEvent.TurnType.BANK)
    planar_direction_input.clear()
    assert planar_direction_input.direction() == (0, FlightEvent.Direction.NONE)
    planar_direction_input.set_input(0, 10, FlightEvent.Direction.LEFT, FlightEvent.TurnType.COURSE)
    planar_direction_input.clear()
    assert planar_direction_input.direction() == (0, FlightEvent.Direction.NONE)


def test_set_enabled_false_disables_options(planar_direction_input):
    """Test that setting enabled to False disables the elevation change input."""
    planar_direction_input.setEnabled(False)
    assert not planar_direction_input.left_turn.isEnabled()
    assert not planar_direction_input.right_turn.isEnabled()
    assert not planar_direction_input.no_turn.isEnabled()


def test_calling_direction_after_clearing_the_input_returns_the_default_values(planar_direction_input):
    """Test that calling direction after clearing the input returns the default values."""
    planar_direction_input.set_input(10, 0, FlightEvent.Direction.LEFT, FlightEvent.TurnType.BANK)
    planar_direction_input.clear()
    assert planar_direction_input.direction() == (0, FlightEvent.Direction.NONE)
    planar_direction_input.set_input(0, 10, FlightEvent.Direction.LEFT, FlightEvent.TurnType.COURSE)
    planar_direction_input.clear()
    assert planar_direction_input.direction() == (0, FlightEvent.Direction.NONE)


def test_calling_direction_after_disabling_the_input_returns_the_default_values(planar_direction_input):
    """Test that calling direction after disabling the input returns the default values."""
    planar_direction_input.setEnabled(False)
    assert planar_direction_input.direction() == (0, FlightEvent.Direction.NONE)


def test_calling_direction_empty_input_returns_the_default_values(planar_direction_input):
    """Test that calling direction with an empty input returns the default values."""
    planar_direction_input.set_input(0, 0, FlightEvent.Direction.NONE, FlightEvent.TurnType.NONE)
    assert planar_direction_input.direction() == (0, FlightEvent.Direction.NONE)


def test_empty_input_with_direction_raises_value_error(planar_direction_input):
    """Test that calling direction with an empty input raises a ValueError."""
    planar_direction_input.set_input(10, 0, FlightEvent.Direction.LEFT, FlightEvent.TurnType.BANK)
    planar_direction_input.banking_angle.clear()
    with pytest.raises(ValueError):
        _ = planar_direction_input.direction()
