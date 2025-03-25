# pylint: disable=missing-docstring
# pylint: disable=redefined-outer-name
import pytest
import numpy as np
from qgis.PyQt.QtCore import QObject
from qgis.PyQt.QtTest import QSignalSpy
from qgis.core import QgsVectorLayer, QgsProject
from FlightPath.FlightPathHandler import FlightPathHandler
from FlightPath.FlightPath import FlightPath
from FlightPath.FlightEvent import FlightEvent
from Units.Velocity import Velocity

LAYER1 = "layer1"
LAYER2 = "layer2"


@pytest.fixture
def flight_handler():
    return FlightPathHandler()


@pytest.fixture
def sample_flight_path():
    return FlightPath(initial_position=np.array([[0], [0], [0]]),
                      initial_velocity=Velocity(150)
                      )


@pytest.fixture
def sample_flight_event():
    return FlightEvent(start_time=0, end_time=10)


def test_init(flight_handler: FlightPathHandler):
    assert isinstance(flight_handler, QObject)
    assert flight_handler.flight_paths == {}
    assert not flight_handler.currentId


def test_set_current_id_returns_false_if_id_is_empty(flight_handler: FlightPathHandler):
    assert not flight_handler.set_current_id("")


def test_set_current_id_returns_false_if_id_is_not_changed(flight_handler: FlightPathHandler):
    assert flight_handler.set_current_id(LAYER1)
    assert not flight_handler.set_current_id(LAYER1)


def test_add_event_to_layer_without_path_does_nothing(flight_handler: FlightPathHandler, sample_flight_event: FlightEvent):
    assert flight_handler.set_current_id(LAYER1)
    flight_handler.add_event(sample_flight_event)
    assert LAYER1 not in flight_handler


def test_add_path_to_new_layer(flight_handler: FlightPathHandler, sample_flight_path: FlightPathHandler):
    # Test adding path to new layer
    assert flight_handler.set_current_id(LAYER1)
    flight_handler.add_path(sample_flight_path)
    assert len(flight_handler) == 1
    assert flight_handler.path() == sample_flight_path

    path_changed_spy = QSignalSpy(flight_handler.flight_path_changed)
    # Test adding another path to existing layer
    new_path = FlightPath(initial_position=np.array(
        [[1], [1], [1]]), initial_velocity=Velocity(100))
    assert flight_handler.set_current_id(LAYER2)
    assert len(path_changed_spy) == 0
    flight_handler.add_path(new_path)

    assert len(flight_handler) == 2
    assert flight_handler.path() == new_path

    assert flight_handler.set_current_id(LAYER1)
    assert len(path_changed_spy) == 1
    assert path_changed_spy[0][0] == sample_flight_path
    assert flight_handler.path() == sample_flight_path
    assert len(flight_handler) == 2

    assert flight_handler.set_current_id(LAYER2)
    assert len(path_changed_spy) == 2
    assert path_changed_spy[1][0] == new_path
    assert flight_handler.path() == new_path
    assert len(flight_handler) == 2


def test_flight_path_changed_is_emitted_on_modify_path(flight_handler: FlightPathHandler, sample_flight_path: FlightPath):
    flight_handler.set_current_id(LAYER1)
    flight_handler.add_path(sample_flight_path)

    spy = QSignalSpy(flight_handler.flight_path_changed)
    modified_path = FlightPath(initial_position=np.array([[5], [5], [5]]),
                               initial_velocity=Velocity(200),
                               heading=np.radians(20)
                               )

    flight_handler.modify_path(modified_path)

    assert len(spy) == 1
    # first signal's first argument is the modified path
    assert spy[0][0] == modified_path

    assert flight_handler.path().initial_velocity == modified_path.initial_velocity
    assert np.allclose(flight_handler.path().initial_position,
                       modified_path.initial_position)
    assert np.allclose(flight_handler.path().R, modified_path.R)


def test_path_changed_is_not_emitted_on_add_event(flight_handler: FlightPathHandler, sample_flight_path: FlightPath, sample_flight_event: FlightEvent):
    flight_handler.currentId = LAYER1
    flight_handler.add_path(sample_flight_path)

    spy = QSignalSpy(flight_handler.flight_event_saved)
    flight_handler.add_event(sample_flight_event)

    assert len(spy) == 0


def test_path_changed_is_not_emitted_on_event_remove(flight_handler: FlightPathHandler, sample_flight_path: FlightPath, sample_flight_event: FlightEvent):
    flight_handler.currentId = LAYER1
    flight_handler.add_path(sample_flight_path)

    assert LAYER1 in flight_handler

    spy = QSignalSpy(flight_handler.flight_event_saved)

    # Add event to path first
    current_path = flight_handler.path()
    assert current_path is not None
    current_path.add_event(sample_flight_event)

    assert flight_handler[LAYER1] == sample_flight_path == current_path
    # Test removal
    flight_handler.remove_event(sample_flight_event)
    assert sample_flight_event not in current_path
    assert len(spy) == 0


def test_add_multiple_paths_to_same_layer_is_valid(flight_handler: FlightPathHandler, sample_flight_path: FlightPath):
    flight_handler.set_current_id(LAYER1)
    flight_handler.add_path(sample_flight_path)
    flight_handler.add_path(sample_flight_path)
    assert len(flight_handler.paths()) == 2


def test_index_operator_returns_path_for_non_existing_id_throws_key_error(flight_handler: FlightPathHandler):
    with pytest.raises(KeyError):
        _ = flight_handler[LAYER1]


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
    current_path = handler_path.get_path()
    assert current_path[0].start_time == -100
    assert current_path[0].addon.value == 100
    assert current_path[0].addon.option == FlightEvent.AddOn.Option.CORRIDOR
    assert current_path[0].addon.count == 1
    assert current_path[1].end_time == 0
    assert current_path[2].end_time == 10
    assert current_path[3].end_time == 25


def test_flight_path_handler_from_dict_no_currentid_raises_type_error():
    path_layer = QgsVectorLayer("Point?crs=epsg:4326", "test_layer", "memory")
    project = QgsProject.instance()
    assert project is not None
    project.addMapLayer(path_layer)
    test_dict = {
        # no current_id
        "flight_paths": {
        }
    }
    with pytest.raises(TypeError):
        _ = FlightPathHandler.from_dict(test_dict)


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


def test_flight_path_handler_modiy_events(flight_handler, sample_flight_path, sample_flight_event):
    flight_handler.set_current_id("test_layer")
    flight_handler.add_path(sample_flight_path)
    flight_handler.add_event(sample_flight_event)
    modified_event = FlightEvent(0, 150)
    flight_handler.modify_event(sample_flight_event, modified_event)
    current_path = flight_handler.path().get_path()
    assert len(current_path) == 1
    assert current_path[0].start_time == modified_event.start_time
    assert current_path[0].end_time == modified_event.end_time


def test_flight_path_handler_remove_event_none_does_nothing(flight_handler, sample_flight_path, sample_flight_event):
    flight_handler.set_current_id("test_layer")
    flight_handler.add_path(sample_flight_path)
    flight_handler.add_event(sample_flight_event)
    flight_handler.remove_event(None)
    assert len(flight_handler.path())
