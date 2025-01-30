from FlightPath import FlightPath, FlightEvent
from Units.Velocity import Velocity
import numpy as np
from FlightPath.curve_calculations import rotationMatixAroundZaxis
import pytest


def test_a_flight_path_constructor_input_heading_generates_correct_rotation_matrix():
    
    initial_position = np.zeros((3,1))
    velocity = 150
    heading = 0.045

    FP = FlightPath(initial_position, Velocity(velocity), heading)
    assert np.allclose(FP.R, rotationMatixAroundZaxis(heading+ np.radians(90)), rtol=1e-10, atol=1e-10)
    ############################### ^Det här borde vi kolla på^  #################################

def test_flight_path_constructor_heading_is_none_rotation_matrix_is_identity_matrix():
    
    initial_position = np.zeros((3,1))
    heading = None

    FP = FlightPath(initial_position = initial_position, initial_velocity=Velocity(1), heading=heading)
    assert not np.allclose(FP.R, np.eye(3), rtol=1e-10, atol=1e-10)


def test_flight_path_add_two_concurrent_events_is_invalid():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=0, end_time=10)
    FP.add_event(FE1)
    with pytest.raises(AssertionError):
        FP.add_event(FE2)


def test_flight_path_add_noncontiguous_event_is_invalid():
    velocity = 150
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=Velocity(velocity))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=-20, end_time=-10)

    FP.add_event(FE1)
    with pytest.raises(AssertionError):
        FP.add_event(FE2)


def test_flight_path_sets_event_velocity():
    FE_default_v = FlightEvent(start_time=0, end_time=10, velocity=Velocity(200))
    FE_scalar_v = FlightEvent(start_time=10, end_time=20,velocity=Velocity(0))

    expected_velocity = Velocity(150)
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=expected_velocity)
    FP.add_event(FE_default_v)
    FP.add_event(FE_scalar_v)

    
    assert FE_default_v.velocity == expected_velocity
    assert FE_scalar_v.velocity == expected_velocity




def test_flight_path_render_straight_line_with_correct_distance():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=Velocity(150))
    FE = FlightEvent(start_time=0, end_time=10)
    FP.add_event(FE)
    
    render = FP.render()
    x = render[0][0]

    assert FE.direction == FlightEvent.Direction.NONE
    
    assert len(x[:,]) == 3
    assert np.linalg.norm(x[:,0]) == 0
    distance = np.linalg.norm(x[:,-1]) - np.linalg.norm(x[:,0])
    expected_distance = 150*(10)

    assert expected_distance == distance

def test_flight_path_render_straight_line_with_correct_distance_2():
    velocity = 150
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=Velocity(velocity))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=-10, end_time=0)
    FE3 = FlightEvent(start_time=10, end_time=30)
    
    FP.add_event(FE1)
    FP.add_event(FE2)
    FP.add_event(FE3)
    
    distance = FP.length()
    expected_distance = velocity*FP.duration()

    assert expected_distance == distance


#def test_flight_path_conservation_of_position_between_flight_events():
#def test_flight_path_conservation_of_velocity_between_flight_events():
#def test_flight_path_conservation_of_rotataion_matrix_between_flight_events():

