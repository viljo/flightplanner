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
