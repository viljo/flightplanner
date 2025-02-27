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
