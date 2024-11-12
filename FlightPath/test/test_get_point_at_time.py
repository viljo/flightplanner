import pytest
from FlightPath import FlightPath, CurveParameters, CurveDirection
from qgis.core import QgsPoint, QgsLineString
import math

# Unit tests for point_at_time
def test_find_point_at_time():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    time_scale_line = FlightPath(QgsLineString([start_point, end_point]))

    # Define a time on the curve
    time = 5

    # Find the point on the curve at the given time
    point_at_time = time_scale_line.get_point_at_time(time)

    assert point_at_time is not None

    # Assert that the found point matches the expected point
    assert point_at_time == QgsPoint(5, 0)

def test_find_point_at_time_on_curve_with_heading():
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
        heading= math.pi / 4
    )

    # Overwrite the curve to the TimeScaleLine
    time_scale_line.add_segment(start_point=start_point, cp=curve_params)

    # Define a time on the curve
    time = 5

    # Find the point on the curve at the given time
    point_at_time = time_scale_line.get_point_at_time(time)

    # Assert that the found point matches the expected point
    assert point_at_time is not None

    assert pytest.approx(point_at_time.x()) == 3.5355339
    assert pytest.approx(point_at_time.y()) == 3.5355339

def test_find_point_at_time_on_curve_with_heading_and_speed():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    time_scale_line = FlightPath(QgsLineString([start_point, end_point]))

    # Define the curve data
    curve_params = CurveParameters(
        speed=2,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= CurveDirection.NONE,
        heading= math.pi / 2
    )

    # Overwrite the curve in the TimeScaleLine
    time_scale_line.add_segment(start_point=start_point, cp=curve_params)

    # Define a time on the curve
    time = 5

    # Find the point on the curve at the given time
    point_at_time = time_scale_line.get_point_at_time(time)

    assert point_at_time is not None

    # Assert that the found point matches the expected point
    assert pytest.approx(point_at_time.x()) == 0
    assert pytest.approx(point_at_time.y()) == 2.5