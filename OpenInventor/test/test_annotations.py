# pylint: disable=missing-module-docstring
# pylint: disable=missing-function-docstring
import math
import numpy as np
import pytest
import FlightPath
from Units import Velocity
from qgis.core import (
    QgsPointXY,
    QgsAnnotationPointTextItem,
    QgsVectorLayer,
    QgsTextFormat,
    QgsPalLayerSettings
)
from qgis.PyQt.QtGui import QFont, QColor

from OpenInventor import Node
import OpenInventor


@pytest.fixture
def default_layer():
    layer = QgsVectorLayer("LineString?EPSG:4378", "Test Layer", "memory")
    layer.startEditing()
    text_format = QgsTextFormat()
    text_format.setFont(QFont("Arial", 18, QFont.Bold))
    text_format.setColor(QColor(255, 0, 0))
    label_settings = QgsPalLayerSettings()
    label_settings.setFormat(text_format)
    label_settings.enabled = True
    label_settings.drawLabels = True
    layer.commitChanges()
    assert layer.isValid(), "Failed to create a valid QgsVectorLayer"
    return layer


@pytest.fixture
def empty_path():
    return FlightPath.FlightPath(np.array([[100], [100], [0]]), Velocity(100))


@pytest.fixture
def default_path_with_event(empty_path: FlightPath.FlightPath):
    e = FlightPath.FlightEvent(0, 100)
    empty_path.add_event(e)
    yield empty_path
    empty_path.remove_event(e)


def test_fromQGisAnnotations_empty():
    annotations = []
    result = Node.fromQGisAnnotations(annotations)
    assert not result


def test_fromQGisAnnotations_single():
    a = QgsAnnotationPointTextItem("Test Annotation", QgsPointXY(1, 1))
    angle = 0.5
    a.setAngle(angle)
    annotations = [
        a
    ]
    result = Node.fromQGisAnnotations(annotations, 100)
    assert result

    assert len(result.nodes) == 1
    root = result.nodes[0]
    assert root.name == "TransformSeparator"
    for n in root.nodes:
        if n.name == "Coordinate3":
            assert len(n.properties) == 1
            assert n.properties[0].name == "point"
            assert isinstance(n.properties[0].value, list)
        elif n.name == "Translation":
            assert len(n.properties) == 1
            assert n.properties[0].name == "translation"
            assert n.properties[0].value == [1, 1, 100]
        elif n.name == "Rotation":
            assert len(n.properties) == 1
            assert n.properties[0].name == "rotation"
            assert n.properties[0].value == [
                math.cos(angle), math.sin(angle), 1, 0]
        elif n.name == "Scale":
            assert len(n.properties) == 1
            assert n.properties[0].name == "scaleFactor"
            assert n.properties[0].value == [10, 10, 10]


def test_fromQGisAnnotations_multiple():
    annotations = [
        QgsAnnotationPointTextItem("Annotation 1", QgsPointXY(1, 1)),
        QgsAnnotationPointTextItem("Annotation 2", QgsPointXY(2, 2))
    ]
    result = Node.fromQGisAnnotations(annotations)
    assert result


def test_fromQGisAnnotations_invalid():
    annotations = [
        QgsAnnotationPointTextItem("Invalid Annotation", QgsPointXY())
    ]
    assert Node.fromQGisAnnotations(annotations) is None


def test_get_labels_empty_layer(default_layer):
    result = OpenInventor.get_labels(default_layer)
    assert not result


def test_get_labels_no_labels_yields_empty_result(default_layer, empty_path: FlightPath.FlightPath):
    track = FlightPath.Track(empty_path)
    track.render(default_layer)
    # No labels should be added to the layer
    result = OpenInventor.get_labels(default_layer)
    assert not result


def test_get_labels_from_path_returns_list_of_items(default_layer: QgsVectorLayer, default_path_with_event: FlightPath.FlightPath):
    track = FlightPath.Track(default_path_with_event)
    track.render(default_layer)

    result = OpenInventor.get_labels(default_layer)
    assert result
    # 10 minor and 3 major time markers for a 100-second path
    assert len(result) == 13
    assert result[0].text() == "10.0"  # First major time marker


def test_export_labels_to_openinventor(default_layer: QgsVectorLayer, default_path_with_event: FlightPath.FlightPath):
    track = FlightPath.Track(default_path_with_event)
    track.render(default_layer)

    labels = OpenInventor.get_labels(default_layer)
    assert labels
    result: Node | None = Node.fromQGisAnnotations(labels)
    assert result
    assert isinstance(result.nodes, list)
    for node in result.nodes:
        assert node.name == "TransformSeparator"
