import pytest
from FlightPath import FlightPath, FlightEvent, calculate_curve
from qgis.core import QgsPoint, QgsLineString
import math

# Unit tests for curve data

def test_flight_event_on_curve():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    flight_path = FlightPath(QgsLineString([start_point, end_point]))

    # Define the curve data
    flight_event = FlightEvent(
        speed=1,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= FlightEvent.Direction.NONE,
        heading=0
    )

    # Define a point on the curve
    point_on_curve = QgsPoint(5, 0)

    # Find the CurveData using the point on the curve
    found_flight_event = flight_path.get_flight_event(point_on_curve)

    # Assert that the found CurveData matches the added CurveData
    assert found_flight_event == flight_event


def test_add_curve_and_find_flight_event():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    flight_path = FlightPath(QgsLineString([start_point, end_point]))


    # Define the curve data
    flight_event = FlightEvent(
        speed=1,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= FlightEvent.Direction.NONE,
        heading=0
    )

    # Add the curve to the TimeScaleLine
    flight_path.add_segment(start_point=start_point, cp=flight_event)

    # Define a point on the curve
    point_on_curve = QgsPoint(5, 0)

    # Find the CurveData using the point on the curve
    found_flight_event = flight_path.get_flight_event(point_on_curve)

    # Assert that the found CurveData matches the added CurveData
    assert found_flight_event == flight_event

def test_add_curve_and_find_flight_event_no_curve():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    flight_path = FlightPath(QgsLineString([start_point, end_point]))

    # Define a point not on the curve
    point_not_on_curve = QgsPoint(5, 5)

    # Find the CurveData using the point not on the curve
    found_flight_event = flight_path.get_flight_event(point_not_on_curve)

    # Assert that the found CurveData is None
    assert found_flight_event is None

def test_add_curve_and_find_flight_event_multiple_curves():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    flight_path = FlightPath(QgsLineString([start_point, end_point]))

    # Define the curve data
    flight_event = FlightEvent(
        speed=1,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= FlightEvent.Direction.NONE,
        heading=0
    )

    # Add the curve to the TimeScaleLine
    flight_path.add_segment(start_point=start_point, cp=flight_event)

    # Define a new start and end points for the curve
    start_point = QgsPoint(10, 0)
    end_point = QgsPoint(20, 0)

    # Define the curve data for the new curve
    flight_event = FlightEvent(
        speed=1,
        start_time=10,
        duration=20,
        banking_angle=0,
        direction= FlightEvent.Direction.NONE,
        heading=0
    )

    # Add the new curve to the TimeScaleLine
    flight_path.add_segment(start_point=start_point, cp=flight_event)

    # Define a point on the new curve
    point_on_new_curve = QgsPoint(15, 0)

    # Find the CurveData using the point on the new curve
    found_flight_event = flight_path.get_flight_event(point_on_new_curve)

    assert found_flight_event is not None
    # Assert that the found CurveData matches the new CurveData
    assert found_flight_event == flight_event

def test_add_curve_and_find_flight_event_with_heading():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(10, 0)

    # Create a TimeScaleLine instance
    flight_path = FlightPath(QgsLineString([start_point, end_point]))

    # Define the curve data
    flight_event = FlightEvent(
        speed=1,
        start_time=0,
        duration=10,
        banking_angle=0,
        direction= FlightEvent.Direction.NONE,
        heading=math.pi / 4
    )

    # Add the curve to the TimeScaleLine
    flight_path.add_segment(start_point=start_point, cp=flight_event)

    # Define a point on the new curve
    point_on_new_curve = QgsPoint(5, 5)

    # Find the CurveData using the point on the new curve
    found_flight_event = flight_path.get_flight_event(point_on_new_curve)

    assert found_flight_event is not None

    # Assert that the found_flight_event matches the original CurveData
    assert found_flight_event == flight_event

def test_add_curve_and_find_flight_event_with_heading_and_banking_angle():
    # Define start and end points for the curve
    start_point = QgsPoint(0, 0)
    end_point = QgsPoint(1000, 0)

    # Create a TimeScaleLine instance
    flight_path = FlightPath(line = QgsLineString([start_point, end_point]), initial_speed=10)

    # Define the curve data
    flight_event = FlightEvent(
        speed=10,
        start_time=5,
        duration=15,
        banking_angle=15.0,
        direction=FlightEvent.Direction.LEFT,
        heading=0
    )

    # Add the curve to the TimeScaleLine
    flight_path.add_curve(flight_event.start_time, flight_event.duration, math.degrees(flight_event.banking_angle), flight_event.direction)

    # Define a point on the new curve

    point_on_new_curve = flight_path.get_point_at_time(15)
    assert point_on_new_curve is not None
    # assert pytest.approx(point_on_new_curve.x(), 0.005) == 78.8245
    # assert pytest.approx(point_on_new_curve.y(), 0.005) == 64.5134

    # Find the CurveData using the point on the new curve
    found_flight_event = flight_path.get_flight_event(point_on_new_curve)

    assert found_flight_event is not None

    # Assert that the found_flight_event matches the original CurveData
    assert found_flight_event == flight_event

if __name__ == "__main__":
    pytest.main()
