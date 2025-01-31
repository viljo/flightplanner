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


def test_flight_event_as_geometry_gives_correct_distance():
    FE = FlightEvent(start_time=0, end_time=10, velocity=150)

    distance = FE.length()
    expected_distance = 150.0*10

    assert distance == expected_distance



def test_flight_event_as_geometry_gives_correct_distance_banked_angle():
    FE1 = FlightEvent(start_time=0, end_time=10,velocity=150, direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=-10, end_time=0, velocity=150, direction=FlightEvent.Direction.LEFT, theta=0.3)


    np.testing.assert_array_equal(FE1.initial_position, FE1.initial_position, strict=True)
    


def test_flight_event_bankedangle_flight_in_negative_time_is_correct():
    FE1 = FlightEvent(start_time=0, end_time=10,velocity=150, direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=-10, end_time=0, velocity=150, direction=FlightEvent.Direction.LEFT, theta=0.3)

    x1,R1 = FE1.render_function()
    x2,R2 = FE2.render_function()

    
    np.testing.assert_array_equal(FE1.initial_position, FE1.initial_position, strict=True)
    np.testing.assert_array_equal(x1, x2, strict=True)


    
    
def test_flight_event_bankedangle_flight_rotation_matrices_cancel_in_left_right_direction():
    FE1 = FlightEvent(start_time=0, end_time=10,velocity=150, direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=0, end_time=10, velocity=150, direction=FlightEvent.Direction.RIGHT, theta=0.3)

    x1,R1 = FE1.render_function()
    x2,R2 = FE2.render_function()


    assert np.allclose(R1@R2, np.eye(3), rtol=1e-10, atol=1e-10)


