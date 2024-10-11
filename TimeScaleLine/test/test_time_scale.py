
import pytest
from qgis.core import QgsPoint, QgsLineString, QgsProject
from qgis.PyQt.QtGui import QColor
from TimeScaleLine import LineSegment, TimeScaleLine
import math

# Unit tests for LineSegment class
def test_line_segment_length_straight():
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)
    curve = QgsLineString([start_point, end_point])
    segment = LineSegment(0, 10, curve, 1, 0)
    assert segment.length() == 10

def test_line_segment_length_curve():
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)
    curve = QgsLineString([start_point, end_point])
    segment = LineSegment(0, 10, curve, 1, 30)
    # Length of the curve (arc length)
    g = 9.81
    radius = segment.speed**2 / (g * math.tan(math.radians(segment.angle)))
    expected_length = radius * (segment.duration() * segment.speed / radius)
    assert math.isclose(segment.length(), expected_length, rel_tol=1e-5)

def test_line_segment_duration():
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)
    curve = QgsLineString([start_point, end_point])
    segment = LineSegment(0, 10, curve, 1, 0)
    assert segment.duration() == 10

def test_line_segment_interpolate():
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)
    curve = QgsLineString([start_point, end_point])
    segment = LineSegment(0, 10, curve, 1, 0)
    assert segment.interpolate(5) == QgsPoint(5, 0)

# Unit tests for TimeScaleLine class
def test_time_scale_line_initialization():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    assert len(widget.segments) == 1
    assert widget.segments[0].speed == 1.0

def test_time_scale_line_add_segment():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    widget.add_segment(10, 20, QgsPoint(10, 0), 15.0)
    assert len(widget.segments) == 2
    assert widget.segments[1].start_time == 10
    assert widget.segments[1].end_time == 20

def test_time_scale_line_modify_segment():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    widget.add_segment(10, 20, QgsPoint(10, 0), 15.0)
    widget.modify_segment(1, 10, 25, 30.0)
    assert widget.segments[1].start_time == 10
    assert widget.segments[1].end_time == 25

def test_time_scale_line_time_to_length():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    assert widget.time_to_length(5) == 5

def test_time_scale_line_get_point_at_time():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    assert widget.get_point_at_time(5) == QgsPoint(5, 0)

def test_time_scale_line_get_tangent_at_time():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    dx, dy = widget.get_tangent_at_time(5)

    assert math.atan2(dy, dx) == 0 # tangent is horizontal

def test_new_segment_overlaps_with_existing():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    widget.add_curve(0, 10, 15.0)
    assert len(widget.segments) == 1


def test_time_scale_line_add_curve():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    widget.add_curve(5, 10, 30)
    assert len(widget.segments) == 2

def test_time_scale_line_set_speed():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    widget.set_speed(2.0)
    widget.add_segment(10, 20, QgsPoint(10, 0), 15.0)
    assert widget.segments[1].speed == 2.0

def test_time_scale_line_handle_overlapping_segments():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    widget.add_curve(5, 10, 15.0)
    widget.add_curve(8, 15, -15.0)
    assert len(widget.segments) == 3
    assert widget.segments[0].start_time == 0
    assert widget.segments[0].end_time == 15
    assert widget.segments[0].curve.startPoint() == QgsPoint(0, 0)
    assert widget.segments[0].curve.endPoint() == QgsPoint(8, 5)

def test_time_scale_line_adjust_subsequent_segments():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    widget.add_curve(10, 20, 15.0)
    widget.add_curve(5, 10, 30)
    assert len(widget.segments) == 4
    assert widget.segments[1].start_time == 5
    assert widget.segments[1].end_time == 10
    # assert widget.segments[2].start_time == 10
    assert widget.segments[2].curve.startPoint() == widget.segments[1].curve.endPoint()

def test_time_scale_line_add_ticks_with_labels():
    line = QgsLineString([QgsPoint(0, 0), QgsPoint(10, 0)])
    widget = TimeScaleLine(line, QColor("blue"), initial_speed=1.0)
    widget.add_ticks()
    annotations = QgsProject.instance().annotationManager().annotations()
    assert len(annotations) > 0
    for annotation in annotations:
        assert annotation.document().toPlainText().endswith('s')
