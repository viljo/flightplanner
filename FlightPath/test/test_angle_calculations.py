import pytest
from FlightPath import FlightPath, FlightEvent
from qgis.core import QgsPoint
import numpy as np

def test_straight_flight_no_heading():
    """
    Test the straight flight path with no heading.
    """
    start_time = 0
    end_time = 100
    initial_position = np.array([[0], [0], [0]])
    direction = FlightEvent.Direction.NONE
    inclination = 0
    addon = FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE, 1, 1)
    flight_events = [FlightEvent(start_time=start_time, end_time=end_time, velocity=100, direction=direction, addon=addon)]
    flight_path = FlightPath(initial_position, start_time, end_time, 0, inclination, flight_events)
    path = flight_path.get_path()
    assert len(path) == 1
    x, _ = flight_path.render()[-1]
    assert x[0] == np.array([[0], [0], [0]])