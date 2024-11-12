import pytest
from FlightPath import calculate_end_point, calculate_curve, CurveParameters, CurveDirection
from qgis.core import QgsPoint
import math

def test_calculate_end_point_45_degrees_left():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 50, start_time = 0, duration  = 10, banking_angle = 45, direction = CurveDirection.LEFT, heading = math.pi / 2)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == -157.670380
    assert pytest.approx(end_point.y(), abs = 0.05) == 235.588880
    assert pytest.approx(new_heading, 0.001) == 3.532796

def test_calculate_end_point_90_degrees_is_invalid():
    with pytest.raises(AssertionError):
        _ = CurveParameters(speed = 50, start_time = 0, duration  = 10, banking_angle = 90, direction = CurveDirection.LEFT, heading = 0)

def test_calculate_end_point_50_degrees_right():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 50, start_time = 0, duration  = 10, banking_angle = 60,  direction = CurveDirection.RIGHT, heading = 0)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == 37.3543557
    assert pytest.approx(end_point.y(), abs = 0.05) == -289.445428

def test_straight_line_east():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 1, start_time = 0, duration  = 10, banking_angle = 0, direction = CurveDirection.NONE, heading = 0)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == 10
    assert pytest.approx(end_point.y(), abs = 0.05) == 0
    assert pytest.approx(new_heading) == 0

def test_straight_line_north():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 1, start_time = 0, duration  = 10, banking_angle = 0, direction = CurveDirection.NONE, heading =  1.571)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == 0
    assert pytest.approx(end_point.y(), abs = 0.05) == 10
    assert pytest.approx(new_heading) == cd.heading

def test_straight_line_west():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 1, start_time = 0, duration  = 10, banking_angle = 0, direction = CurveDirection.NONE, heading = 3.142)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == -10
    assert pytest.approx(end_point.y(), abs = 0.05) == 0
    assert pytest.approx(new_heading) == cd.heading

def test_straight_line_south():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 1, start_time = 0, duration  = 10, banking_angle = 0, direction = CurveDirection.NONE, heading =  3 * math.pi / 2)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == 0
    assert pytest.approx(end_point.y(), abs = 0.05) == -10
    assert pytest.approx(new_heading) == cd.heading

def test_straight_line_ne():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 1, start_time = 0, duration  = 10, banking_angle = 0, direction = CurveDirection.NONE, heading = math.pi / 4)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == 7.071
    assert pytest.approx(end_point.y(), abs = 0.05) == 7.071
    assert pytest.approx(new_heading) == cd.heading

def test_straight_line_nw():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 1, start_time = 0, duration  = 10, banking_angle = 0, direction = CurveDirection.NONE, heading = 3 * math.pi / 4)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == -7.071
    assert pytest.approx(end_point.y(), abs = 0.05) == 7.071
    assert pytest.approx(new_heading) == cd.heading

def test_straight_line_sw():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 1, start_time = 0, duration  = 10, banking_angle = 0, direction = CurveDirection.NONE, heading = 5 * math.pi / 4)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == -7.071
    assert pytest.approx(end_point.y(), abs = 0.05) == -7.071
    assert pytest.approx(new_heading) == cd.heading

def test_45degree_south_west():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 50, start_time = 0, duration  = 10, banking_angle = 45, direction = CurveDirection.RIGHT, heading = 3 * math.pi / 2)
    end_point, new_heading = calculate_end_point(start_point, cd)
    assert pytest.approx(end_point.x(), abs = 0.05) == -157.670380
    assert pytest.approx(end_point.y(), abs = 0.05) == -235.588880
    assert pytest.approx(new_heading) == 2.7503889

def test_calculate_curve_45_left():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 50, start_time = 0, duration  = 10, banking_angle = 45, direction = CurveDirection.LEFT, heading = 0)
    curve, new_heading = calculate_curve(start_point, cd)
    assert pytest.approx(curve.startPoint().x(), abs = 0.05) == 0
    assert pytest.approx(curve.startPoint().y(), abs = 0.05) == 0
    assert pytest.approx(curve.endPoint().x(), abs = 0.05) == -235.5888805
    assert pytest.approx(curve.endPoint().y(), abs = 0.05) == 352.01361
    assert pytest.approx(new_heading, 0.001) == 1.962

def test_calculate_curve_50_right():
    start_point = QgsPoint(0, 0)
    cd = CurveParameters(speed = 50, start_time = 0, duration  = 10, banking_angle = 60, direction = CurveDirection.RIGHT, heading = 0)
    curve, new_heading = calculate_curve(start_point, cd)
    assert pytest.approx(curve.startPoint().x(), abs = 0.05) == 0
    assert pytest.approx(curve.startPoint().y(), abs = 0.05) == 0
    assert pytest.approx(curve.endPoint().x(), abs = 0.05) == 37.3543557
    assert pytest.approx(curve.endPoint().y(), abs = 0.05) == -289.445428
    assert pytest.approx(new_heading, 0.001) == 2.8849