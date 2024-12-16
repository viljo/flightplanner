from FlightPath import FlightPath, FlightEvent
import numpy as np
import random
from FlightPath.curve_calculations import rotationMatixAroundZaxis


def test_a_flight_path_constructor_input_initial_position_dimensions_are_3by1():
    
    initial_position = np.zeros((3,1))
    start_time = 0
    end_time = 1E4
    heading = 0.045

    FP = FlightPath(initial_position, start_time, end_time, heading)
    assert FP.initial_position.ndim == 2
    assert np.shape(FP.initial_position) == (3,1)

def test_a_flight_path_constructor_input_initial_position_and_set_initial_position_are_the_same():
    
    initial_position = np.zeros((3,1))
    start_time = 0
    end_time = 1E4
    heading = 0.045

    FP = FlightPath(initial_position, start_time, end_time, heading)
    assert np.allclose(FP.initial_position, initial_position, rtol=1e-10, atol=1e-10)


def test_a_flight_path_constructor_start_time_is_correct():
    
    initial_position = np.zeros((3,1))
    start_time = 0
    end_time = 1E4
    heading = 0.045

    FP = FlightPath(initial_position, start_time, end_time, heading)
    assert FP.start_time == start_time


def test_a_flight_path_constructor_end_time_is_correct():
    
    initial_position = np.zeros((3,1))
    start_time = 0
    end_time = 1E4
    heading = 0.045

    FP = FlightPath(initial_position, start_time, end_time, heading)
    assert FP.end_time == end_time

def test_a_flight_path_constructor_end_time_is_larger_than_start_time():
    initial_position = np.zeros((3,1))
    start_time = 0
    end_time = 1E4
    heading = 0.045

    FP = FlightPath(initial_position, start_time, end_time, heading)
    assert FP.end_time > FP.start_time


def test_a_flight_path_constructor_input_heading_generates_correct_rotation_matrix():
    
    initial_position = np.zeros((3,1))
    start_time = 0
    end_time = 1E4
    heading = 0.045

    FP = FlightPath(initial_position, start_time, end_time, heading)
    assert np.allclose(FP.R, rotationMatixAroundZaxis(heading+ np.radians(90)), rtol=1e-10, atol=1e-10)
    ############################### ^Det här borde vi kolla på^  #################################

def test_flight_path_constructor_heading_is_none_rotation_matrix_is_identity_matrix():
    
    initial_position = np.zeros((3,1))
    start_time = 0
    end_time = 1E4
    heading = None

    FP = FlightPath(initial_position, start_time, end_time, heading)
    assert np.allclose(FP.R, np.eye(3), rtol=1e-10, atol=1e-10)
