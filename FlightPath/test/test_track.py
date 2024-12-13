import pytest
from FlightPath.Widgets import Track
from FlightPath import FlightPath, FlightEvent
from FlightPath.Widgets import Track
from qgis.core import QgsGeometry, QgsPointXY, QgsPoint, QgsLineString
from FlightPath.curve_calculations import rotationMatixAroundZaxis
import numpy as np

def test_straight_track():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10000, 0)])
    events = [FlightEvent(0, 100, 100, FlightEvent.Direction.NONE, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE))]
    track = Track(events, line)
    assert track.length() == 10000
    assert track.interpolate(0).asPoint() == QgsPointXY(0, 0)
    assert track.interpolate(1000).asPoint() == QgsPointXY(1000, 0)
    assert track.interpolate(500).asPoint() == QgsPointXY(500, 0)

def test_straight_then_30_degree_to_the_left():
    import os

    for name, value in os.environ.items():
        print("{0}: {1}".format(name, value))

    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10000, 0)])
    events = [FlightEvent(20, 100, 100, FlightEvent.Direction.LEFT, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE))]
    track = Track(events, line)
    assert track.length() == 10000
    assert track.interpolate(0).asPoint() == QgsPointXY(0, 0)
    assert track.interpolate(1000).asPoint() == QgsPointXY(1000, 0)
    assert track.interpolate(500).asPoint() == QgsPointXY(500, 0)
    endpoint = track.interpolate(track.length()).asPoint()
    print(endpoint)
    assert pytest.approx(endpoint.x()) != 10000
    assert pytest.approx(endpoint.y()) != 0
    assert pytest.approx(endpoint.x()) == 10000

def test_add_events_to_track():
    events = [
        FlightEvent(0, 20, 100, FlightEvent.Direction.NONE, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE)),
        FlightEvent(20, 40, 100, FlightEvent.Direction.RIGHT, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE), 20),
        FlightEvent(40, 100, 100, FlightEvent.Direction.LEFT, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE), 20),
        ]
    path = FlightPath(initial_position = np.array([[0],[0],[0]]),
                      start_time = 0,
                      end_time=100,
                      flight_events=events
                      )
    linestring = path.as_linestring()
    # assert np.allclose(endR, expected, atol=1e-2, rtol=1e-2)
    track = Track([], linestring)
    assert 9950 < track.length() < 10000
    track.__apply_events__(100, events)
    assert 9950 < track.length() < 10000
    assert track.interpolate(0).asPoint() == QgsPointXY(0, 0)
    point = track.interpolate(3000).asPoint()
    assert  2979 == pytest.approx(point.x(), rel= 1e-2, abs = 1e-2)
    assert -180 == pytest.approx(point.y(), rel= 1e-2, abs = 1e-2)

    point = track.interpolate(track.length()).asPoint()
    assert 8422 == pytest.approx(point.x(), rel= 1e-2, abs = 1e-2)
    assert 1030 == pytest.approx(point.y(), rel= 1e-2, abs = 1e-2)