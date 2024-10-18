import pytest
from TimeScaleLine import calculate_end_point, is_left_turn, calculate_curve
from qgis.core import QgsPoint
import math

def test_calculate_end_point_45_degrees():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 45
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 0)
    assert pytest.approx(end_point.x(), abs = 0.05) == 7.071
    assert pytest.approx(end_point.y(), abs = 0.05) == 7.071
    assert pytest.approx(new_heading, 0.001) == 0.785

def test_calculate_end_point_90_degrees():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 90
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 0)
    assert pytest.approx(end_point.x(), abs = 0.05) == 0
    assert pytest.approx(end_point.y(), abs = 0.05) == 10
    assert pytest.approx(new_heading, 0.001) == 1.571

def test_calculate_end_point_180_degrees():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 180
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 0)
    assert pytest.approx(end_point.x(), abs = 0.05) == -10
    assert pytest.approx(end_point.y(), abs = 0.05) == 0
    assert pytest.approx(new_heading, 0.001) == 3.142

def test_is_left_turn():
    assert is_left_turn(-1)
    assert not is_left_turn(1)
    assert not is_left_turn(0)

def test_straight_line_east():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 0
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 0)
    assert pytest.approx(end_point.x(), abs = 0.05) == 10
    assert pytest.approx(end_point.y(), abs = 0.05) == 0
    assert pytest.approx(new_heading) == 0

def test_straight_line_north():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 0
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 1.571)
    assert pytest.approx(end_point.x(), abs = 0.05) == 0
    assert pytest.approx(end_point.y(), abs = 0.05) == 10
    assert pytest.approx(new_heading) == 1.571

def test_straight_line_west():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 0
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 3.142)
    assert pytest.approx(end_point.x(), abs = 0.05) == -10
    assert pytest.approx(end_point.y(), abs = 0.05) == 0
    assert pytest.approx(new_heading) == 3.142

def test_straight_line_south():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 0
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 3 * math.pi / 2)
    assert pytest.approx(end_point.x(), abs = 0.05) == 0
    assert pytest.approx(end_point.y(), abs = 0.05) == -10
    assert pytest.approx(new_heading) == 3 * math.pi / 2

def test_straight_line_ne():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 0
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, math.pi / 4)
    assert pytest.approx(end_point.x(), abs = 0.05) == 7.071
    assert pytest.approx(end_point.y(), abs = 0.05) == 7.071
    assert pytest.approx(new_heading) == math.pi / 4

def test_straight_line_nw():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 0
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 3 * math.pi / 4)
    assert pytest.approx(end_point.x(), abs = 0.05) == -7.071
    assert pytest.approx(end_point.y(), abs = 0.05) == 7.071
    assert pytest.approx(new_heading) == 3 * math.pi / 4

def test_straight_line_sw():
    start_point = QgsPoint(0, 0)
    speed = 1
    duration = 10
    angle = 0
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, 5 * math.pi / 4)
    assert pytest.approx(end_point.x(), abs = 0.05) == -7.071
    assert pytest.approx(end_point.y(), abs = 0.05) == -7.071
    assert pytest.approx(new_heading) == 5 * math.pi / 4