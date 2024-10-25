
import pytest
from qgis.core import QgsPoint, QgsLineString, QgsProject
from qgis.PyQt.QtGui import QColor
from FlightPath import LineSegment, FlightPath
from FlightPath.CurveParameters import CurveParameters, CurveDirection
import math

# Unit tests for LineSegment class
def test_line_segment_length_straight():
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)
    curve = QgsLineString([start_point, end_point])
    cd = CurveParameters(speed = 1, start_time = 0, duration = 10, banking_angle = 0, direction = CurveDirection.NONE, heading = 0)
    segment = LineSegment(curve, cd)
    assert segment.length() == 10

def test_line_segment_length_curve():
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)
    cd = CurveParameters(speed = 1, start_time = 0, duration = 10, banking_angle = 45, direction = CurveDirection.NONE, heading = 0)
    curve = QgsLineString([start_point, end_point])
    segment = LineSegment(curve, cd)
    # Length of the curve (arc length)
    assert math.isclose(segment.length(), curve.length(), rel_tol=1e-5)

def test_line_segment_duration():
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)
    curve = QgsLineString([start_point, end_point])
    cd = CurveParameters(speed = 1, start_time = 0, duration = 10, banking_angle = 0, direction = CurveDirection.NONE, heading = 0)
    segment = LineSegment(curve, cd)
    assert segment.curve_params.end_time() == 10

def test_line_segment_interpolate():
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)
    curve = QgsLineString([start_point, end_point])
    cd = CurveParameters(speed = 1, start_time = 0, duration = 10, banking_angle = 0, direction = CurveDirection.NONE, heading = 0)
    segment = LineSegment(curve, cd)
    assert segment.interpolate(5) == QgsPoint(5, 0)

# Unit tests for TimeScaleLine class
def test_time_scale_line_initialization():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=1.0)
    assert len(widget.segments) == 1
    assert widget.segments[0].curve_params.speed == 1.0

def test_time_scale_line_add_segment():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=1.0)
    cd = CurveParameters(speed = 15.0, start_time = 10, duration = 20, banking_angle = 0, direction = CurveDirection.NONE, heading = 0)
    widget.add_segment(QgsPoint(10, 0), cd)
    assert len(widget.segments) == 2
    assert widget.segments[1].curve_params.start_time == 10
    assert widget.segments[1].curve_params.end_time() == 30

def test_time_scale_line_modify_segment():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=1.0)
    cd = CurveParameters(speed = 15.0, start_time = 10, duration = 20, banking_angle = 0, direction = CurveDirection.NONE, heading = 0)
    widget.add_segment(QgsPoint(10, 0), cd)
    widget.modify_segment(1, 10, 25, 30.0, CurveDirection.LEFT)
    assert widget.segments[1].curve_params.start_time == 10
    assert widget.segments[1].curve_params.end_time() == 35

def test_time_scale_line_time_to_length():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=1.0)
    assert widget.time_to_length(5) == 5

def test_time_scale_line_get_point_at_time():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=1.0)
    assert widget.get_point_at_time(5) == QgsPoint(5, 0)

def test_time_scale_line_get_tangent_at_time():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=1.0)
    dx, dy = widget.get_tangent_at_time(5)

    assert math.atan2(dy, dx) == 0 # tangent is horizontal

def test_new_segment_overlaps_with_existing():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(100, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=10)
    widget.add_curve(0, 10, 15.0, CurveDirection.LEFT)
    assert len(widget.segments) == 1


def test_time_scale_line_add_curve():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(100, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=10)
    widget.add_curve(5, 10, 30, CurveDirection.LEFT)
    assert len(widget.segments) == 2
    assert widget.segments[1].curve_params.start_time == 5
    assert widget.segments[1].curve_params.end_time() == 15
    assert widget.segments[1].curve.startPoint() == QgsPoint(50, 0)

def test_time_scale_line_set_speed():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=1.0)
    widget.set_speed(2.0)
    cd = CurveParameters(speed = 2.0, start_time = 10, duration = 20, banking_angle = 15.0, direction = CurveDirection.NONE, heading = 0)
    widget.add_segment(QgsPoint(10, 0), cd)
    assert widget.segments[1].curve_params.speed == 2.0

def test_time_scale_line_handle_overlapping_segments():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(100, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=10)
    widget.add_curve(5, 5, 15.0, CurveDirection.LEFT)
    widget.add_curve(8, 7, 15.0, CurveDirection.RIGHT)
    print(widget.segments)
    assert len(widget.segments) == 3 # [0-5, 5-8, 8-15]
    assert widget.segments[0].curve_params.start_time == 0
    assert widget.segments[0].curve_params.end_time() == 5
    assert widget.segments[0].curve.startPoint() == QgsPoint(0, 0)
    assert widget.segments[0].curve.endPoint() == QgsPoint(50, 0)
    assert widget.segments[1].curve_params.start_time == 5
    assert widget.segments[1].curve_params.end_time() == 8
    assert widget.segments[1].curve.startPoint() == widget.segments[0].curve.endPoint()
    assert pytest.approx(widget.segments[1].curve.endPoint().x()) == 20.0
    assert pytest.approx(widget.segments[1].curve.endPoint().y()) == 6.144466323222701e-05
    assert widget.segments[2].curve_params.start_time == 8
    assert widget.segments[2].curve_params.end_time() == 15
    assert widget.segments[2].curve.startPoint() == widget.segments[1].curve.endPoint()
    # assert widget.segments[2].curve.endPoint() == QgsPoint(5, -5)

def test_time_scale_line_adjust_subsequent_segments():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(1000, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=100)
    widget.add_curve(10, 10, 15.0, CurveDirection.LEFT)
    assert len(widget.segments) == 2
    widget.add_curve(6, 4, 30, CurveDirection.RIGHT)
    print(widget.segments)
    assert len(widget.segments) == 3 # [0-6, 6-10, 10-20]
    assert widget.segments[1].curve_params.start_time == 6
    assert widget.segments[1].curve_params.end_time() == 10

    assert widget.segments[2].curve_params.start_time == 10
    assert widget.segments[2].curve_params.end_time() == 20
    assert widget.segments[2].curve.startPoint() == widget.segments[1].curve.endPoint()

def test_time_scale_line_add_ticks_with_labels():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = FlightPath(line, QColor("blue"), initial_speed=1.0)
    widget.add_ticks()
    annotations = QgsProject.instance().annotationManager().annotations()
    assert len(annotations) > 0
    for annotation in annotations:
        assert annotation.document().toPlainText().endswith('s')
