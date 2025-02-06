# pylint: disable=missing-module-docstring
# pylint: disable=missing-function-docstring
import pytest
import numpy as np
from qgis.core import QgsPoint
from Units import Velocity
from FlightPath import FlightPath, FlightEvent, Track

def test_straight_track():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(0, 100))
    track = Track(path).as_linestring()
    track_length = track.length()
    assert pytest.approx(track.length(), abs = 0.05) == 10000
    assert track.startPoint() == QgsPoint(0, 0, 0)
    assert track.interpolatePoint(track_length/20) == QgsPoint(0, 500, 0)
    assert track.interpolatePoint(track_length/10) == QgsPoint(0, 1000, 0)
    assert track.endPoint() == QgsPoint(0, 10000, 0)

def test_straight_then_30_degree_to_the_left():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(0, 20, direction=FlightEvent.Direction.NONE, theta=0))
    path.add_event(FlightEvent(20, 30, direction=FlightEvent.Direction.LEFT, theta=20))
    path.add_event(FlightEvent(30, 100, direction=FlightEvent.Direction.NONE, theta=0))

    track = Track(path).as_linestring()
    track_length = track.length()
    assert pytest.approx(track_length, abs = 0.05) == 10000
    assert track.startPoint() == QgsPoint(0, 0, 0)
    endpoint = track.endPoint()
    assert int(endpoint.y()) == 9537
    assert int(endpoint.x()) == -2623
