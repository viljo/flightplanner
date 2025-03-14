# pylint: disable=missing-docstring
# pylint: disable=redefined-outer-name
import pytest
import numpy as np
from PyQt5.QtCore import QObject
from PyQt5.QtTest import QSignalSpy
from FlightPath.FlightPathHandler import FlightPathHandler
from FlightPath.FlightPath import FlightPath
from FlightPath.FlightEvent import FlightEvent
from Units import Velocity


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
    assert sample_flight_event not in flight_handler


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
