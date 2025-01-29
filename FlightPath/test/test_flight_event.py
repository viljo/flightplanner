from FlightPath import FlightEvent
import numpy as np

def test_velocity_equal_to_zero():
    FE_default_v = FlightEvent(start_time=0, end_time=10)
    FE_scalar_v = FlightEvent(start_time=0, end_time=10,velocity=0)
    FE_array_v = FlightEvent(start_time=0, end_time=10,velocity=np.zeros((3,1)))

    #assert True 
    np.testing.assert_array_equal(FE_default_v.velocity, np.zeros((3,1)), strict=True)
    np.testing.assert_array_equal(FE_scalar_v.velocity, np.zeros((3,1)), strict=True)
    np.testing.assert_array_equal(FE_array_v.velocity, np.zeros((3,1)), strict=True)


def test_flight_event_as_geometry_distance():
    FE = FlightEvent(start_time=0, end_time=10, velocity=150)

    distance = FE.length()
    expected_distance = 150.0*10

    assert distance == expected_distance

def test_straight_climb():
    # Test climbing flight
    start_time = 0
    end_time = 100
    velocity = 100  # m/s
    initial_position = np.array([[0], [0], [0]])
    target_elevation = 10000  # meters

    fe = FlightEvent(start_time, end_time, velocity, FlightEvent.Direction.UP, elevation_delta=target_elevation)
    fe.set_initial_position(initial_position)

    x, _ = fe.render_function()

    # Check start and end elevations
    assert x[2, 0] == 0
    assert np.isclose(x[2, -1], target_elevation)

    # Check constant climb rate
    climb_rates = np.diff(x[2, :]) / fe.dt
    assert np.allclose(climb_rates, climb_rates[0], rtol=1e-5)
    assert x[2,-1] == target_elevation

def test_straight_descent():
    # Test descending flight
    start_time = 0
    end_time = 50
    velocity = 100  # m/s
    initial_position = np.array([[0], [0], [5000]])
    target_elevation = 0  # meters

    fe = FlightEvent(start_time, end_time, velocity, FlightEvent.Direction.DOWN, elevation_delta=target_elevation - initial_position[2, 0])
    fe.set_initial_position(initial_position)

    x, _ = fe.render_function()

    # Check start and end elevations
    assert x[2, 0] == 5000
    assert x[2, -1] == target_elevation

    # Check constant descent rate
    descent_rates = np.diff(x[2, :]) / fe.dt
    assert np.allclose(descent_rates, descent_rates[0], rtol=1e-5)
