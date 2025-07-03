# pylint: disable=missing-module-docstring
# pylint: disable=missing-function-docstring
import pytest
import numpy as np
from qgis.core import QgsPoint, QgsGeometryUtils
from Units import Velocity
from FlightPath import FlightPath, FlightEvent, Track, TrackSymbolizer


def test_straight_track():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(0, 100))
    track = Track(path).as_linestring()
    track_length = track.length()
    assert pytest.approx(track.length(), abs=0.05) == 10000
    assert track.startPoint() == QgsPoint(0, 0, 0)
    assert track.interpolatePoint(track_length/20) == QgsPoint(0, 500, 0)
    assert track.interpolatePoint(track_length/10) == QgsPoint(0, 1000, 0)
    assert track.endPoint() == QgsPoint(0, 10000, 0)


def test_straight_then_30_degree_to_the_left():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(
        0, 20, direction=FlightEvent.Direction.NONE, theta=0))
    path.add_event(FlightEvent(
        20, 30, direction=FlightEvent.Direction.LEFT, turntype=FlightEvent.TurnType.BANK, theta=np.radians(20)))
    path.add_event(FlightEvent(
        30, 100, direction=FlightEvent.Direction.NONE, theta=0))

    track = Track(path).as_linestring()
    track_length = track.length()
    assert pytest.approx(track_length, abs=0.05) == 10000
    assert track.startPoint() == QgsPoint(0, 0, 0)
    endpoint = track.endPoint()
    assert int(endpoint.y()) == 9537
    assert int(endpoint.x()) == -2623


def test_track_time_markers_is_centered_on_t0():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(0, 100))
    path.add_event(FlightEvent(-100, 0))
    track = Track(path)
    t0_point = QgsGeometryUtils.closestPoint(
        track.main_line,
        track.t0_marker.interpolatePoint(track.t0_marker.length() / 2)
    )
    # t0 should be in the middle of the path, because the path is symmetrical
    mid_path = track.main_line.interpolatePoint(track.main_line.length() / 2)
    assert t0_point == mid_path


def test_track_time_markers_negative_time_is_based_on_duration():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(-100, 0))
    track = Track(path)
    assert track.minor_time_markers
    # markers are added from negative to positive
    assert track.minor_time_markers[8].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "-1"
    assert track.minor_time_markers[7].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "-2"

    assert track.major_time_markers[0].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "-90"
    assert track.major_time_markers[1].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "-60"
    assert track.major_time_markers[2].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "-30"


def test_track_time_markers_positive_time_is_based_on_duration():
    path = FlightPath(np.array([[0], [0], [0]]), Velocity(100))
    path.add_event(FlightEvent(0, 100))
    track = Track(path)
    assert track.minor_time_markers
    # markers are added from negative to positive
    assert track.minor_time_markers[0].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "1"
    assert track.minor_time_markers[1].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "2"

    assert track.major_time_markers[0].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "10"
    assert track.major_time_markers[1].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "30"
    assert track.major_time_markers[2].attribute(
        TrackSymbolizer.TIMESTAMP_FIELD) == "60"
