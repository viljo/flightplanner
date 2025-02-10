#pylint disable=missing-function-docstring
from os import path
import numpy as np
from qgis.PyQt.QtTest import QSignalSpy
from qgis.core import QgsVectorLayer, QgsProject
from FlightPath.Widgets.FlightEventTimeline import FlightEventTimeline
from FlightPath import FlightPath
from FlightPath.FlightEvent import FlightEvent
from Units.Velocity import Velocity
def test_timeline_is_cleared_when_layer_is_changed(qapp):
    path_layer_1 = QgsVectorLayer("Point?crs=epsg:4326", "path_layer_1", "memory")
    path_layer_2 = QgsVectorLayer("Point?crs=epsg:4326", "path_layer_2", "memory")
    path_1 = FlightPath(np.array([[0], [100], [0]]), Velocity(150))
    path_1_event = FlightEvent(0, 20)
    path_1.add_event(path_1_event)
    path_2 = FlightPath(np.array([[100], [0], [0]]), Velocity(150))
    path_2_event = FlightEvent(-10, 0)
    path_2.add_event(path_2_event)

    project = QgsProject.instance()
    assert project is not None
    project.addMapLayers([path_layer_1, path_layer_2])
    timeline = FlightEventTimeline()
    path_changed_spy = QSignalSpy(timeline.path_changed)
    timeline.set_current_id(path_layer_1.id())
    assert timeline.currentId() == path_layer_1.id()
    timeline.add_path(path_1)
    assert timeline.path() == path_1

    timeline.set_current_id(path_layer_2.id())
    timeline.add_path(path_2)
    assert timeline.currentId() == path_layer_2.id()
    assert timeline.path() == path_2

    timeline.set_current_id(path_layer_2.id())
    assert len(path_changed_spy) == 0


    timeline.set_current_id(path_layer_1.id())
    timeline.refresh(path_layer_1.id())
    assert len(path_changed_spy) == 1
    assert path_changed_spy[-1] == path_1
    assert timeline.currentId() == path_layer_1.id()
    assert timeline.path() == path_1

    timeline.set_current_id(path_layer_2.id())
    timeline.refresh(path_layer_2.id())
    assert len(path_changed_spy) == 2
    assert path_changed_spy[-1] == path_2
    assert timeline.currentId() == path_layer_2.id()
    assert timeline.path() == path_2

    # assert timeline.
