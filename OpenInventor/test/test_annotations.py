# pylint: disable=missing-module-docstring
# pylint: disable=missing-function-docstring
import math
import numpy as np
import FlightPath
from Units import Velocity
from qgis.core import (
    QgsPointXY,
    QgsAnnotationPointTextItem,
    QgsVectorLayer
)
from OpenInventor import Node
import OpenInventor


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
    assert root.name == "Separator"
    for n in root.nodes:
        if n.name == "Text3":
            assert len(n.properties) == 1
            assert n.properties[0].name == "string"
            assert n.properties[0].value == "Test Annotation"
        elif n.name == "Translation":
            assert len(n.properties) == 1
            assert n.properties[0].name == "translation"
            assert n.properties[0].value == [1, 1, 100]
        elif n.name == "RotationXYZ":
            assert len(n.properties) == 2
            assert n.properties[0].name == "x"
            assert n.properties[0].value == math.cos(angle)
            assert n.properties[1].name == "y"
            assert n.properties[1].value == math.sin(angle)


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


def test_get_labels_empty_layer():
    layer = QgsVectorLayer()
    result = OpenInventor.get_labels(layer)
    assert not result


def test_get_labels_no_labels():
    layer = QgsVectorLayer("LineString?EPSG:4378", "Test Layer", "memory")
    path = FlightPath.FlightPath(np.zeros((3, 1)), Velocity(100))
    track = FlightPath.Track(path)
    track.render(layer)
    result = OpenInventor.get_labels(layer)
    assert not result


def test_get_labels_from_path():
    layer = QgsVectorLayer("LineString?EPSG:4378", "Test Layer", "memory")
    path = FlightPath.FlightPath(np.zeros((3, 1)), Velocity(100))
    path.add_event(FlightPath.FlightEvent(0, 100))
    track = FlightPath.Track(path)
    track.render(layer)

    result = OpenInventor.get_labels(layer)
    assert result
    # 10 minor and 3 major time markers for a 100-second path
    assert len(result) == 13
    assert result[0].text() == "10.0"  # First major time marker
