
import math
import pytest
from FlightPath.Widgets.FlightEventInputs.FlightByDuration import FlightByDuration
from FlightPath.FlightEvent import FlightEvent
from FlightPath.test.test_relation_manager import none_relation
from Units.Distance import Distance
from Units.Velocity import Velocity


@pytest.fixture()
def default_panel(qapp):
    return FlightByDuration()


def test_flight_by_duration_load_event_with_elevation_change_works(default_panel: FlightByDuration):

    ev = FlightEvent(
        0,
        100,
        Velocity(100),
        FlightEvent.Direction.UP,
        delta_elevation=Distance(100)
    )
    default_panel.load_event(ev)
    assert default_panel.elevation_direction.direction() == (
        Distance(100), FlightEvent.Direction.UP
    )


def test_flight_by_duration_load_none_event_clears_fields(default_panel: FlightByDuration):
    ev = FlightEvent(
        0,
        100,
        Velocity(100),
        FlightEvent.Direction.UP,
        delta_elevation=Distance(100)
    )
    default_panel.load_event(ev)
    assert default_panel.elevation_direction.direction() == (
        Distance(100), FlightEvent.Direction.UP
    )

    default_panel.load_event(None)
    assert default_panel.elevation_direction.direction() == (
        Distance(0), FlightEvent.Direction.NONE
    )
    assert default_panel.end_time_input.text() == ""
    assert default_panel.start_time_input.text() == ""


def test_flight_by_duration_load_event_with_turn_is_valid(default_panel: FlightByDuration):
    ev = FlightEvent(
        0,
        100,
        Velocity(100),
        FlightEvent.Direction.LEFT,
        FlightEvent.TurnType.BANK,
        theta=math.radians(30)
    )
    default_panel.load_event(ev)
    assert default_panel.planar_direction.direction() == (
        30, FlightEvent.Direction.LEFT
    )


def test_flight_by_duration_only_loads_events_by_duration(default_panel: FlightByDuration):
    ev = FlightEvent(
        0,
        100,
        Velocity(100),
        FlightEvent.Direction.LEFT,
        FlightEvent.TurnType.BANK,
        theta=math.radians(30),
        etype=FlightEvent.Type.BY_LENGTH
    )
    default_panel.load_event(ev)

    assert default_panel.end_time_input.text() == ""
    assert default_panel.start_time_input.text() == ""
