import pytest
import numpy as np
from qgis.core import QgsPointXY
from FlightPath import FlightPath, FlightEvent, Track
from Units.Velocity import Velocity

def test_straight_track():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(0, 100, Velocity(100), FlightEvent.Direction.NONE, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE)))
    track = Track(path).as_geometry()
    assert track.length() == 10000
    assert track.interpolate(0).asPoint() == QgsPointXY(0, 0)
    assert track.interpolate(1000).asPoint() == QgsPointXY(1000, 0)
    assert track.interpolate(500).asPoint() == QgsPointXY(500, 0)

def test_straight_then_30_degree_to_the_left():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(0, 20, Velocity(100), FlightEvent.Direction.NONE, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE), 0))
    path.add_event(FlightEvent(20, 100, Velocity(100), FlightEvent.Direction.LEFT, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE), 30))
    track = Track(path).as_geometry()
    track_length = track.length()
    assert track.length() == 10000
    assert track.interpolate(0).asPoint() == QgsPointXY(0, 0)
    assert track.interpolate(1000/track_length).asPoint() == QgsPointXY(1000, 0)
    assert track.interpolate(500/track_length).asPoint() == QgsPointXY(500, 0)
    endpoint = track.interpolate(track.length()).asPoint()
    print(endpoint)
    assert pytest.approx(endpoint.x()) != 10000
    assert pytest.approx(endpoint.y()) != 0
    assert pytest.approx(endpoint.x()) == 10000

def test_add_events_to_track():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(0, 20, Velocity(100), FlightEvent.Direction.NONE, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE)))
    path.add_event(FlightEvent(20, 40, Velocity(100), FlightEvent.Direction.RIGHT, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE), 20))
    path.add_event(FlightEvent(40, 100, Velocity(100), FlightEvent.Direction.LEFT, FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE), 20))

    # assert np.allclose(endR, expected, atol=1e-2, rtol=1e-2)
    track = Track(path).as_geometry()
    track_length = track.length()
    assert 9950 < track.length() < 10000
    assert track.interpolate(0).asPoint() == QgsPointXY(0, 0)
    point = track.interpolate(3000/track_length).asPoint()
    assert  2979 == pytest.approx(point.x(), rel= 1e-2, abs = 1e-2)
    assert -180 == pytest.approx(point.y(), rel= 1e-2, abs = 1e-2)

    point = track.interpolate(track_length).asPoint()
    assert 8422 == pytest.approx(point.x(), rel= 1e-2, abs = 1e-2)
    assert 1030 == pytest.approx(point.y(), rel= 1e-2, abs = 1e-2)