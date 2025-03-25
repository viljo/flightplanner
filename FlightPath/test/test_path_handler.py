# pylint disable=missing-function-docstring

import numpy as np
from FlightPath.FlightPathHandler import FlightPathHandler
from qgis.PyQt.QtTest import QSignalSpy
from qgis.core import QgsVectorLayer, QgsProject
from FlightPath.Widgets.FlightEventTimeline import FlightEventTimeline
from FlightPath import FlightPath
from FlightPath.FlightEvent import FlightEvent
from Units.Velocity import Velocity


def test_flight_path_handler_is_cleared_when_layer_is_changed(qapp):
    path_layer_1 = QgsVectorLayer(
        "Point?crs=epsg:4326", "path_layer_1", "memory")
    path_layer_2 = QgsVectorLayer(
        "Point?crs=epsg:4326", "path_layer_2", "memory")
    path_1 = FlightPath(np.array([[0], [100], [0]]), Velocity(150))
    path_1_event = FlightEvent(0, 20)
    path_1.add_event(path_1_event)
    path_2 = FlightPath(np.array([[100], [0], [0]]), Velocity(150))
    path_2_event = FlightEvent(-10, 0)
    path_2.add_event(path_2_event)

    project = QgsProject.instance()
    assert project is not None
    project.addMapLayers([path_layer_1, path_layer_2])
    path_handler = FlightPathHandler()
    path_changed_spy = QSignalSpy(path_handler.flight_path_changed)
    path_handler.set_current_id(path_layer_1.id())
    assert path_handler.currentId == path_layer_1.id()
    path_handler.add_path(path_1)
    assert path_handler.path() == path_1

    path_handler.set_current_id(path_layer_2.id())
    path_handler.add_path(path_2)
    assert path_handler.currentId == path_layer_2.id()
    assert path_handler.path() == path_2

    path_handler.set_current_id(path_layer_2.id())
    assert len(path_changed_spy) == 0

    path_handler.set_current_id(path_layer_1.id())
    assert len(path_changed_spy) == 1
    assert path_changed_spy[-1][0] == path_1
    assert path_handler.currentId == path_layer_1.id()
    assert path_handler.path() == path_1

    path_handler.set_current_id(path_layer_2.id())
    assert len(path_changed_spy) == 2
    assert path_changed_spy[-1][0] == path_2
    assert path_handler.currentId == path_layer_2.id()
    assert path_handler.path() == path_2


def test_flight_path_handler_to_dict():
    path_layer = QgsVectorLayer("Point?crs=epsg:4326", "test_layer", "memory")
    project = QgsProject.instance()
    assert project is not None
    project.addMapLayer(path_layer)

    path = FlightPath(np.array([[10], [20], [30]]), Velocity(200))
    event = FlightEvent(0, 15)
    path.add_event(event)

    path_handler = FlightPathHandler()
    path_handler.set_current_id(path_layer.id())
    path_handler.add_path(path)

    dict_data = path_handler.to_dict()
    assert dict_data["current_id"] == path_layer.id()
    dict_path = dict_data["flight_paths"][path_layer.id()][0]
    assert dict_path["initial_velocity"]["velocity"] == 200
    assert len(dict_path["positive_flight_events"]) == 1


def test_flight_path_handler_from_dict():
    path_layer = QgsVectorLayer("Point?crs=epsg:4326", "test_layer", "memory")
    project = QgsProject.instance()
    assert project is not None
    project.addMapLayer(path_layer)

    test_dict = {
        "current_id": path_layer.id(),
        "flight_paths": {
            path_layer.id(): [
                {
                    "initial_position": {
                        "x": 0,
                        "y": 100,
                        "z": 30,
                        "crs": "EPSG:4326"
                    },
                    "initial_velocity": {"velocity": 175, "vtype": Velocity.Type.MS},
                    "R": [
                         [0, 0, 0],
                         [0, 0, 0],
                         [0, 0, 0]
                    ],
                    "negative_flight_events": [
                        {
                            "start_time": -100,
                            "end_time": -10,
                            "addon": {
                                "option": FlightEvent.AddOn.Option.CORRIDOR,
                                "value": 100,
                                "count": 1
                            }
                        },
                        {"start_time": -10, "end_time": 0}
                    ],
                    "positive_flight_events": [
                        {"start_time": 0, "end_time": 10},
                        {"start_time": 10, "end_time": 25}
                    ]
                }
            ]
        }
    }
    # test_dict = json.dumps(test_json)
    path_handler = FlightPathHandler.from_dict(test_dict)
    handler_path = path_handler.path()

    assert path_handler.currentId == path_layer.id()
    assert handler_path.initial_velocity == 175
    assert handler_path.initial_velocity == Velocity(175, Velocity.Type.MS)
    assert len(handler_path) == 4
    current_events = handler_path.events()
    assert current_events[0].start_time == -100
    assert current_events[0].addon.value == 100
    assert current_events[0].addon.option == FlightEvent.AddOn.Option.CORRIDOR
    assert current_events[0].addon.count == 1
    assert current_events[1].end_time == 0
    assert current_events[2].end_time == 10
    assert current_events[3].end_time == 25


def test_flight_path_handler_round_trip_dict():
    path_layer = QgsVectorLayer("Point?crs=epsg:4326", "test_layer", "memory")
    project = QgsProject.instance()
    assert project is not None
    project.addMapLayer(path_layer)

    original_path = FlightPath(np.array([[5], [15], [25]]), Velocity(160))
    original_path.add_event(FlightEvent(0, 20))

    path_handler = FlightPathHandler()
    path_handler.set_current_id(path_layer.id())
    path_handler.add_path(original_path)

    dict_data = path_handler.to_dict()
    new_handler = FlightPathHandler.from_dict(dict_data)
    new_handler_path = new_handler.path()

    assert new_handler.currentId == path_handler.currentId
    assert new_handler_path.initial_velocity == original_path.initial_velocity
    assert len(new_handler_path) == len(original_path)
    assert np.array_equal(
        new_handler_path.initial_position,
        original_path.initial_position
    )
    assert np.array_equal(
        new_handler_path.R,
        original_path.R
    )


def test_flight_path_handler_round_trip_serialization():
    path_layer = QgsVectorLayer("Point?crs=epsg:4326", "test_layer", "memory")
    project = QgsProject.instance()
    assert project is not None
    project.addMapLayer(path_layer)

    original_path = FlightPath(np.array([[5], [15], [25]]), Velocity(160))
    original_path.add_event(FlightEvent(0, 20))

    path_handler = FlightPathHandler()
    path_handler.set_current_id(path_layer.id())
    path_handler.add_path(original_path)

    json_data = path_handler.to_json()
    new_handler = FlightPathHandler.from_json(json_data)
    new_handler_path = new_handler.path()

    assert new_handler.currentId == path_handler.currentId
    assert new_handler_path.initial_velocity == original_path.initial_velocity
    assert len(new_handler_path) == len(original_path)
    assert np.array_equal(
        new_handler_path.initial_position,
        original_path.initial_position
    )
    assert np.array_equal(
        new_handler_path.R,
        original_path.R
    )
