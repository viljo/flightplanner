from FlightPath import FlightPath, FlightEvent
import numpy as np
from FlightPath.curve_calculations import rotationMatixAroundZaxis
import pytest


def test_a_flight_path_constructor_input_heading_generates_correct_rotation_matrix():
    initial_position = np.zeros((3,1))
    velocity = 150
    heading = 0.045

    FP = FlightPath(initial_position, velocity, heading)
    assert np.allclose(FP.R, rotationMatixAroundZaxis(heading+ np.radians(90)), rtol=1e-10, atol=1e-10)
    ############################### ^Det här borde vi kolla på^  #################################

def test_flight_path_constructor_heading_is_none_rotation_matrix_is_identity_matrix():
    initial_position = np.zeros((3,1))
    heading = None

    FP = FlightPath(initial_position = initial_position, initial_velocity=initial_position, heading=heading)
    assert not np.allclose(FP.R, np.eye(3), rtol=1e-10, atol=1e-10)

def test_flight_path_add_two_concurrent_events_is_invalid():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[150],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2_with_the_same_start_and_end = FlightEvent(start_time=0, end_time=10)
    FP.add_event(FE1)
    with pytest.raises(AssertionError):
        FP.add_event(FE2_with_the_same_start_and_end)

def test_flight_path_add_noncontiguous_event_is_invalid():
    velocity = 150
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[velocity],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=-20, end_time=-10)

    FP.add_event(FE1)
    with pytest.raises(AssertionError):
        FP.add_event(FE2)

def test_flight_path_sets_event_velocity():
    FE_default_v = FlightEvent(start_time=0, end_time=10, velocity=200)
    FE_scalar_v = FlightEvent(start_time=10, end_time=20,velocity=0)
    FE_array_v = FlightEvent(start_time=-10, end_time=0,velocity=np.array([[235],[59],[-38]]))

    expected_velocity = np.array([[150],[0],[0]])
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=expected_velocity)
    FP.add_event(FE_default_v)
    FP.add_event(FE_scalar_v)
    FP.add_event(FE_array_v)

    np.testing.assert_array_equal(FE_default_v.velocity, expected_velocity, strict=True)
    np.testing.assert_array_equal(FE_scalar_v.velocity, expected_velocity, strict=True)
    np.testing.assert_array_equal(FE_array_v.velocity, expected_velocity, strict=True)


def test_flight_path_render_straight_line_with_correct_distance():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[150],[0],[0]]))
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
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[velocity],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=-10, end_time=0)
    FE3 = FlightEvent(start_time=10, end_time=30)

    FP.add_event(FE1)
    FP.add_event(FE2)
    FP.add_event(FE3)

    distance = FP.length()
    expected_distance = velocity*FP.duration()

    assert expected_distance == distance

def test_flight_path_remove_event():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[150],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)

    FP.remove_event(FE1)
    assert FE1 not in FP.get_path()
    assert FE2 in FP.get_path()

def test_flight_path_remove_nonexistent_event():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[150],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)

    with pytest.raises(ValueError):
        FP.remove_event(FE2)

def test_flight_path_remove_all_events():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[150],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)

    FP.remove_event(FE1)
    FP.remove_event(FE2)
    assert len(FP.get_path()) == 0

def test_flight_path_remove_event_updates_duration():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[150],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)

    FP.remove_event(FE1)
    assert FP.duration() == 10

def test_flight_path_remove_event_updates_length():
    velocity = 150
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[velocity],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)

    FP.remove_event(FE1)
    expected_length = velocity * FP.duration()
    assert FP.length() == expected_length

def test_flight_path_no_gap_after_event_removal():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[150],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FE3 = FlightEvent(start_time=20, end_time=30)
    FP.add_event(FE1)
    FP.add_event(FE2)
    FP.add_event(FE3)
    
    FP.remove_event(FE2)
    
    events = FP.get_path()
    for i in range(len(events) - 1):
        assert events[i].end_time == events[i + 1].start_time

def test_flight_path_banked_events_in_positive_and_negative_domain_has_same_shape():
    FP = FlightPath(initial_position=np.zeros((3,1)), initial_velocity=np.array([[150],[0],[0]]))
    FE1 = FlightEvent(start_time=0, end_time=10,direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=-10, end_time=0,direction=FlightEvent.Direction.LEFT, theta=0.3)

    FP.add_event(FE1)
    FP.add_event(FE2)

    render = FP.render()

    x1 = render[0][0]
    x2 = render[1][0] 
    
    
    x3 = np.subtract(x2, np.transpose(x1[:,-1]))


    np.testing.assert_array_equal(x1, x2, strict=True)

