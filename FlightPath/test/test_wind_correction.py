from qgis.core import QgsProject
import pytest
from FlightPath import FlightPath, FlightEvent
import numpy as np
from Units.Velocity import Velocity
from Units.Distance import Distance
import json
from unittest.mock import MagicMock, patch


@pytest.fixture()
def FP():
    return FlightPath(np.zeros((3, 1)), Velocity(100))


@pytest.fixture(autouse=True)
def mock_qgsproject_instance():
    storage = {}

    def writeEntry(group, key, value):
        storage[(group, key)] = value
        return True

    def readEntry(group, key, default=None):
        value = storage.get((group, key), default)
        success = (value is not None)
        return value, success

    mock_project = MagicMock()
    mock_project.writeEntry.side_effect = writeEntry
    mock_project.readEntry.side_effect = readEntry

    with patch("qgis.core.QgsProject.instance", MagicMock(return_value=mock_project)):
        yield


def calculate_wind_vector_mirror(wind_data: np.array, pos: np.array):
    # Find the closest height to the input position.
    index = np.argmin(np.abs(wind_data[:, 0] - pos[2]))


    # Construct the wind velocity vector.
    wind_direction = float(wind_data[index, 1])
    wind_direction = (wind_direction + 180) % 360   #Turn wind direction 180 degrees
    wind_speed = float(wind_data[index, 2])
    wind_correction_vector = np.array([[wind_speed*np.sin(np.deg2rad(wind_direction))],
                                       [wind_speed*np.cos(np.deg2rad(wind_direction))],
                                       [0] ])
    return wind_correction_vector


def get_wind_correction_mirror(event: FlightEvent, wind_data: np.array):
    position = event.P.copy()
    #Initialize start parameters
    if event.isInPositiveTimeDomain():
        it_list = list(range(position.shape[1]))   #Iterate cronologically for positive events
        dt = event.dt
    else:
        it_list = list(reversed(range(position.shape[1]))) #Iterate backwards for negative events
        dt = -event.dt
    
    new_position = position.copy()
    
    #Do the correction
    for i in it_list:
        #Continue if first element
        if i == it_list[0]:
            continue

        # Calculate wind and direction vector
        wind_correction_vector = calculate_wind_vector_mirror(wind_data, position[:, i])
        R_vec = event.R[i,:,0]

        # Calculate wind pos diff
        wind_pos_diff = wind_correction_vector * dt

        # Project on course
        wind_pos_diff = (np.dot(wind_pos_diff.T, R_vec)) * R_vec

        index_direction = -1 if event.isInPositiveTimeDomain() else 1   # Previous index direction

        # Apply wind correction
        pos_diff = (position[:, i] - position[:, i + index_direction])
        new_position[:, i] = new_position[:, i + index_direction] + wind_pos_diff.T + pos_diff
            
    return new_position


def save_wind_data(FP: FlightPath):
    #Save wind data
    rows, columns = FP.wind_data.shape
    data = {}

    #Loop to get the items
    for row in range(rows):
        data[row] = {}
        for column in range(columns):
            data[row][column] = str(FP.wind_data[row, column])

    #Convert data to json string
    data_json_str = json.dumps(data, indent=4)

    #Call on QgsProject singleton instance and save data
    project = QgsProject.instance()
    project.writeEntry("WindCorrection", "wind_data", data_json_str)


def turn_test( direction: FlightEvent.Direction, wind_data: np.array, start_time: int, end_time: int, pos_index: int = -1):
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course = 0)

    #Create FlightEvent
    FE = FlightEvent(start_time=start_time, end_time=end_time, direction=direction, turntype=FlightEvent.TurnType.COURSE, theta = np.pi/2)
    FP.add_event(FE)

    #Render and create positions and rotations
    FP.render()

    wind_corr_pos_mirrored = get_wind_correction_mirror(FE, wind_data)
    expected_pos = wind_corr_pos_mirrored[:, -1]

    #Create wind data
    FP.wind_data = wind_data

    save_wind_data(FP)

    #Blow on path
    FP.render()
    
    final_pos = FE.P[:, -1]

    return final_pos, expected_pos


def straight_path_test(course: float, wind_data: np.array, start_time: int, end_time: int, pos_index: int = -1):
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course=course)

    #Create event
    FE = FlightEvent(start_time=start_time, end_time=end_time)
    FP.add_event(FE)

    #Render and create positions and rotations
    FP.render()

    #Create wind data
    FP.wind_data = wind_data

    save_wind_data(FP)

    wind_corr_pos_mirrored = get_wind_correction_mirror(FE, wind_data)
    expected_pos = wind_corr_pos_mirrored[:, -1]

    #Blow on path
    FP.render()

    final_pos = FE.P[:, -1]

    return final_pos, expected_pos



def test_load_wind_data():
    #Create wind data
    FP.wind_data = np.array([[0, 180, 100]])

    save_wind_data(FP)

    initial_position = np.zeros((3, 1))
    velocity = 100
    FP2 = FlightPath(initial_position, Velocity(velocity), course=0)

    FP2.load_wind_data()

    assert np.allclose(FP.wind_data, FP2.wind_data)


def test_straight_path_with_tailwind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 180, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)

def test_straight_path_with_tailwind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 180, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)

def test_straight_path_with_head_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 0, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_straight_path_with_west_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 270, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_straight_path_with_east_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 90, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_straight_path_with_north_west_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 315, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_straight_path_with_north_east_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 45, 100]]), 0, 100)
    
    assert np.allclose(final_pos, expected_pos)


def test_straight_path_with_south_west_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 225, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_straight_path_with_south_east_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 135, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_negative_straight_path_with_tailwind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 180, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_negative_straight_path_with_head_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 0, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_negative_straight_path_with_west_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 270, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_negative_straight_path_with_east_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 90, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_negative_straight_path_with_north_west_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 315, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_negative_straight_path_with_north_east_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 135, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_negative_straight_path_with_south_west_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 225, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_negative_straight_path_with_south_east_wind():
    final_pos, expected_pos = straight_path_test(0, np.array([[0, 135, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_straight_west_path_with_tailwind():
    final_pos, expected_pos = straight_path_test((3*np.pi)/2, np.array([[0, 90, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_straight_south_path_with_tailwind():
    final_pos, expected_pos = straight_path_test(np.pi, np.array([[0, 0, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_straight_negative_south_path_with_tailwind():
    final_pos, expected_pos = straight_path_test(np.pi, np.array([[0, 0, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_straight_east_path_with_tailwind():
    final_pos, expected_pos = straight_path_test(np.pi/2, np.array([[0, 270, 100]]), 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_straight_negative_east_path_with_tailwind():
    final_pos, expected_pos = straight_path_test(np.pi/2, np.array([[0, 270, 100]]), -100, 0, -1)

    assert np.allclose(final_pos, expected_pos)


def test_right_turn_wind_10_ms_0_deg():
    direction = FlightEvent.Direction.RIGHT
    wind_data = np.array([[0, 0, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_right_turn_wind_10_ms_90_deg():
    direction = FlightEvent.Direction.RIGHT
    wind_data = np.array([[0, 90, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_right_turn_wind_10_ms_180_deg():
    direction = FlightEvent.Direction.RIGHT
    wind_data = np.array([[0, 180, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_right_turn_wind_10_ms_270_deg():
    direction = FlightEvent.Direction.RIGHT
    wind_data = np.array([[0, 270, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_left_turn_wind_10_ms_0_deg():
    direction = FlightEvent.Direction.LEFT
    wind_data = np.array([[0, 0, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_left_turn_wind_10_ms_90_deg():
    direction = FlightEvent.Direction.LEFT
    wind_data = np.array([[0, 90, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, 0, 100)

    assert np.allclose(final_pos, expected_pos)

def test_left_turn_wind_10_ms_180_deg():
    direction = FlightEvent.Direction.LEFT
    wind_data = np.array([[0, 180, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_left_turn_wind_10_ms_270_deg():
    direction = FlightEvent.Direction.LEFT
    wind_data = np.array([[0, 270, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, 0, 100)

    assert np.allclose(final_pos, expected_pos)


def test_negative_right_turn_wind_10_ms_0_deg():
    direction = FlightEvent.Direction.RIGHT
    wind_data = np.array([[0, 0, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, -100, 0, 0)

    assert np.allclose(final_pos, expected_pos)


def test_negative_right_turn_wind_10_ms_90_deg():
    direction = FlightEvent.Direction.RIGHT
    wind_data = np.array([[0, 90, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, -100, 0, 0)

    assert np.allclose(final_pos, expected_pos)


def test_negative_right_turn_wind_10_ms_180_deg():
    direction = FlightEvent.Direction.RIGHT
    wind_data = np.array([[0, 180, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, -100, 0, 0)

    assert np.allclose(final_pos, expected_pos)


def test_negative_right_turn_wind_10_ms_270_deg():
    direction = FlightEvent.Direction.RIGHT
    wind_data = np.array([[0, 270, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, -100, 0, 0)

    assert np.allclose(final_pos, expected_pos)


def test_negative_left_turn_wind_10_ms_0_deg():
    direction = FlightEvent.Direction.LEFT
    wind_data = np.array([[0, 0, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, -100, 0, 0)

    assert np.allclose(final_pos, expected_pos)


def test_negative_left_turn_wind_10_ms_90_deg():
    direction = FlightEvent.Direction.LEFT
    wind_data = np.array([[0, 90, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, -100, 0, 0)

    assert np.allclose(final_pos, expected_pos)


def test_negative_left_turn_wind_10_ms_180_deg():
    direction = FlightEvent.Direction.LEFT
    wind_data = np.array([[0, 180, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, -100, 0, 0)

    assert np.allclose(final_pos, expected_pos)


def test_negative_left_turn_wind_10_ms_270_deg():
    direction = FlightEvent.Direction.LEFT
    wind_data = np.array([[0, 270, 10]])
    final_pos, expected_pos = turn_test(direction, wind_data, -100, 0, 0)

    assert np.allclose(final_pos, expected_pos)