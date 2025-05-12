from dis import disco
import pytest
from Units.Distance import Distance
from qgis.PyQt.QtTest import QSignalSpy
from FlightPath.Widgets.Components.ElevationDirectionInput import ElevationDirectionInput
from FlightPath.FlightEvent import FlightEvent


@pytest.fixture
def elevation_direction_input(qapp) -> ElevationDirectionInput:
    """Create an ElevationDirectionInput widget for testing."""
    return ElevationDirectionInput()


def test_default_values(elevation_direction_input: ElevationDirectionInput):
    """Test the default values of the ElevationDirectionInput widget."""
    assert elevation_direction_input.direction() == (
        Distance(0), FlightEvent.Direction.NONE)


def test_set_input(elevation_direction_input: ElevationDirectionInput):
    """Test setting the input value and direction of the ElevationDirectionInput widget."""
    elevation_direction_input.set_input(Distance(10), FlightEvent.Direction.UP)
    assert elevation_direction_input.direction() == (
        Distance(10), FlightEvent.Direction.UP)


def test_set_direction(elevation_direction_input: ElevationDirectionInput):
    """Test setting the direction of the ElevationDirectionInput widget."""
    elevation_direction_input.set_direction(FlightEvent.Direction.UP)
    assert elevation_direction_input.direction() == (
        Distance(0), FlightEvent.Direction.UP)


def test_selectionChanged_is_emitted_after_direction_is_set(elevation_direction_input: ElevationDirectionInput):
    """Test that the selectionChanged signal is emitted after the direction is set."""
    selection_changed_spy = QSignalSpy(
        elevation_direction_input.selectionChanged)
    elevation_direction_input.set_direction(FlightEvent.Direction.UP)
    assert len(selection_changed_spy) == 1
    assert selection_changed_spy[0][0] == FlightEvent.Direction.UP


def test_calling_clear_resets_the_state_of_the_widget_to_its_default_state(elevation_direction_input: ElevationDirectionInput):
    """Test that calling clear resets the state of the widget to its default state."""
    elevation_direction_input.set_input(Distance(10), FlightEvent.Direction.UP)
    elevation_direction_input.clear()
    assert elevation_direction_input.direction() == (
        Distance(0), FlightEvent.Direction.NONE)


def test_set_enabled_false_disables_options(elevation_direction_input: ElevationDirectionInput):
    """Test that setting enabled to False disables the elevation change input."""
    elevation_direction_input.setEnabled(False)
    assert not elevation_direction_input.up_turn.isEnabled()
    assert not elevation_direction_input.no_turn.isEnabled()
    assert not elevation_direction_input.down_turn.isEnabled()


def test_calling_direction_after_clearing_the_input_returns_the_default_values(elevation_direction_input: ElevationDirectionInput):
    """Test that calling direction after clearing the input returns the default values."""
    elevation_direction_input.set_input(Distance(1), FlightEvent.Direction.UP)
    elevation_direction_input.clear()
    assert elevation_direction_input.direction() == (
        Distance(0), FlightEvent.Direction.NONE)


def test_calling_direction_after_disabling_the_input_returns_the_default_values(elevation_direction_input: ElevationDirectionInput):
    """Test that calling direction after disabling the input returns the default values."""
    elevation_direction_input.setEnabled(False)
    assert elevation_direction_input.direction() == (
        Distance(0), FlightEvent.Direction.NONE)


def test_calling_direction_empty_input_returns_the_default_values(elevation_direction_input: ElevationDirectionInput):
    """Test that calling direction with an empty input returns the default values."""
    # elevation_direction_input.set_direction(FlightEvent.Direction.UP)
    elevation_direction_input.set_direction(FlightEvent.Direction.NONE)
    assert elevation_direction_input.direction() == (
        Distance(0), FlightEvent.Direction.NONE)
