import pytest
from FlightPath import LineSegment, FlightPath, CurveParameters, CurveDirection, calculate_curve
from qgis.core import QgsPoint, QgsLineString
import math

# Unit tests for curve data

def test_curve_params_on_curve():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    time_scale_line = FlightPath(QgsLineString([start_point, end_point]))

    # Define the curve data
    curve_params = CurveParameters(
        speed=1,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= CurveDirection.NONE,
        heading=0
    )

    # Define a point on the curve
    point_on_curve = QgsPoint(5, 0)

    # Find the CurveData using the point on the curve
    found_curve_params = time_scale_line.get_curve_params(point_on_curve)

    # Assert that the found CurveData matches the added CurveData
    assert found_curve_params == curve_params


def test_add_curve_and_find_curve_params():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    time_scale_line = FlightPath(QgsLineString([start_point, end_point]))


    # Define the curve data
    curve_params = CurveParameters(
        speed=1,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= CurveDirection.NONE,
        heading=0
    )

    # Add the curve to the TimeScaleLine
    time_scale_line.add_segment(start_point=start_point, cp=curve_params)

    # Define a point on the curve
    point_on_curve = QgsPoint(5, 0)

    # Find the CurveData using the point on the curve
    found_curve_params = time_scale_line.get_curve_params(point_on_curve)

    # Assert that the found CurveData matches the added CurveData
    assert found_curve_params == curve_params

def test_add_curve_and_find_curve_params_no_curve():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    time_scale_line = FlightPath(QgsLineString([start_point, end_point]))

    # Define a point not on the curve
    point_not_on_curve = QgsPoint(5, 5)

    # Find the CurveData using the point not on the curve
    found_curve_params = time_scale_line.get_curve_params(point_not_on_curve)

    # Assert that the found CurveData is None
    assert found_curve_params is None

def test_add_curve_and_find_curve_params_multiple_curves():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    time_scale_line = FlightPath(QgsLineString([start_point, end_point]))

    # Define the curve data
    curve_params = CurveParameters(
        speed=1,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= CurveDirection.NONE,
        heading=0
    )

    # Add the curve to the TimeScaleLine
    time_scale_line.add_segment(start_point=start_point, cp=curve_params)

    # Define a new start and end points for the curve
    start_point = QgsPoint(10, 0)
    end_point = QgsPoint(20, 0)

    # Define the curve data for the new curve
    curve_params = CurveParameters(
        speed=1,
        start_time=10,
        duration=20,
        banking_angle=0,
        direction= CurveDirection.NONE,
        heading=0
    )

    # Add the new curve to the TimeScaleLine
    time_scale_line.add_segment(start_point=start_point, cp=curve_params)

    # Define a point on the new curve
    point_on_new_curve = QgsPoint(15, 0)

    # Find the CurveData using the point on the new curve
    found_curve_params = time_scale_line.get_curve_params(point_on_new_curve)

    assert found_curve_params is not None
    # Assert that the found CurveData matches the new CurveData
    assert found_curve_params == curve_params

def test_add_curve_and_find_curve_params_with_heading():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    time_scale_line = FlightPath(QgsLineString([start_point, end_point]))

    # Define the curve data
    curve_params = CurveParameters(
        speed=1,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= CurveDirection.NONE,
        heading=math.pi / 4
    )

    # Add the curve to the TimeScaleLine
    time_scale_line.add_segment(start_point=start_point, cp=curve_params)

    # Define a point on the new curve
    point_on_new_curve = QgsPoint(5, 5)

    # Find the CurveData using the point on the new curve
    found_curve_params = time_scale_line.get_curve_params(point_on_new_curve)

    assert found_curve_params is not None

    # Assert that the found_curve_params matches the original CurveData
    assert found_curve_params == curve_params

def test_add_curve_and_find_curve_params_with_heading_and_banking_angle():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(1000, 0)

    # Create a TimeScaleLine instance
    time_scale_line = FlightPath(line = QgsLineString([start_point, end_point]), initial_speed=10)

    # Define the curve data
    curve_params = CurveParameters(
        speed=10,
        start_time=5,
        duration=15,
        banking_angle=15.0,
        direction=CurveDirection.LEFT,
        heading=0
    )

    # Add the curve to the TimeScaleLine
    time_scale_line.add_curve(curve_params.start_time, curve_params.duration, math.degrees(curve_params.banking_angle), curve_params.direction)

    # Define a point on the new curve

    point_on_new_curve = time_scale_line.get_point_at_time(15)
    assert point_on_new_curve is not None
    # assert pytest.approx(point_on_new_curve.x(), 0.005) == 78.8245
    # assert pytest.approx(point_on_new_curve.y(), 0.005) == 64.5134

    # Find the CurveData using the point on the new curve
    found_curve_params = time_scale_line.get_curve_params(point_on_new_curve)

    assert found_curve_params is not None

    # Assert that the found_curve_params matches the original CurveData
    assert found_curve_params == curve_params

if __name__ == "__main__":
    pytest.main()
