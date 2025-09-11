from qgis.core import QgsProject
import pytest
from FlightPath import FlightPath, FlightEvent
import numpy as np
from Units.Velocity import Velocity
import json

@pytest.fixture()
def FP():
    return FlightPath(np.zeros((3, 1)), Velocity(100))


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
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course=0)

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 180, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(2e4, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_path_with_head_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 0, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(0, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_path_with_west_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 270, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(1e4, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_path_with_east_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 90, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(1e4, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_path_with_north_west_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 225, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    wind_velocity = 100*np.cos(np.pi/4)

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose((velocity+wind_velocity)*100, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_path_with_north_east_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 135, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    wind_velocity = 100*np.cos(np.pi/4)

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose((velocity+wind_velocity)*100, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_path_with_south_west_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 315, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    wind_velocity = 100*np.cos(np.pi/4)

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose((velocity-wind_velocity)*100, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_path_with_south_east_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 45, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    wind_velocity = 100*np.cos(np.pi/4)

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose((velocity-wind_velocity)*100, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_negative_straight_path_with_tailwind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course=0)

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 180, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(-2e4, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_negative_straight_path_with_head_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 0, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(0, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_negative_straight_path_with_west_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 270, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(-1e4, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_negative_straight_path_with_east_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 90, 100]])

    save_wind_data(FP)
    
    #Blow on path
    FP.render()

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(-1e4, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_negative_straight_path_with_north_west_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 225, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    wind_velocity = 100*np.cos(np.pi/4)

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(-(velocity+wind_velocity)*100, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_negative_straight_path_with_north_east_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 135, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    wind_velocity = 100*np.cos(np.pi/4)

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(-(velocity+wind_velocity)*100, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_negative_straight_path_with_south_west_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 315, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    wind_velocity = 100*np.cos(np.pi/4)

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(-(velocity-wind_velocity)*100, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_negative_straight_path_with_south_east_wind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity))

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 45, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    wind_velocity = 100*np.cos(np.pi/4)

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(-(velocity-wind_velocity)*100, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_west_path_with_tailwind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course=np.pi/2)

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 270, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,-1]

    assert np.allclose(2e4, x_final[0], 1e-10, 1e-10)
    assert np.allclose(0, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_south_path_with_tailwind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course=np.pi)

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 0, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,-1]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(-2e4, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_negative_south_path_with_tailwind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course=np.pi)

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 0, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,0]

    assert np.allclose(0, x_final[0], 1e-10, 1e-10)
    assert np.allclose(2e4, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_east_path_with_tailwind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course=(3*np.pi)/2)

    #Create event
    FE = FlightEvent(start_time=0, end_time=100)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 90, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,-1]

    assert np.allclose(-2e4, x_final[0], 1e-10, 1e-10)
    assert np.allclose(0, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)


def test_straight_negative_east_path_with_tailwind():
    #Create FlightPath
    initial_position = np.zeros((3, 1))
    velocity = 100
    FP = FlightPath(initial_position, Velocity(velocity), course=(3*np.pi)/2)

    #Create event
    FE = FlightEvent(start_time=-100, end_time=0)
    FP.add_event(FE)

    #Create wind data
    FP.wind_data = np.array([[0, 90, 100]])

    save_wind_data(FP)

    #Blow on path
    FP.render()

    x_final = FE.P[:,0]

    assert np.allclose(2e4, x_final[0], 1e-10, 1e-10)
    assert np.allclose(0, x_final[1], 1e-10, 1e-10)
    assert np.allclose(0, x_final[2], 1e-10, 1e-10)