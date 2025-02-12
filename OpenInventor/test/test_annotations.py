# pylint: disable=missing-module-docstring
# pylint: disable=missing-function-docstring
import math
import pytest
from qgis.PyQt.QtCore import QVariant
from qgis.core import (QgsGeometry,
                        QgsField,
                        QgsVectorLayerSimpleLabeling,
                        QgsPalLayerSettings,
                        QgsFeature,
                        QgsPoint,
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
    layer = QgsVectorLayer("Point", "Test Layer", "memory")
    feature = QgsFeature()
    feature.setFields(layer.fields())
    feature.setGeometry(QgsGeometry.fromPoint(QgsPoint(1.0, 1.0, 0)))
    layer.addFeature(feature)
    result = OpenInventor.get_labels(layer)
    assert not result

def test_get_labels_no_features():
    layer = QgsVectorLayer("Point", "Test Layer", "memory")
    layer.startEditing()
    provider = layer.dataProvider()
    assert provider is not None
    provider.addAttributes([QgsField("label", QVariant.String)])
    layer.updateFields()
    layer.setLabelsEnabled(True)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(QgsPalLayerSettings()))
    result = OpenInventor.get_labels(layer)
    assert not result

@pytest.mark.skip(reason="This test is failing due to a bug in QGIS")
def test_get_labels_single():
    layer = QgsVectorLayer("Point", "Test Layer", "memory")
    feature = QgsFeature()
    layer.startEditing()
    provider = layer.dataProvider()
    assert provider is not None
    provider.addAttributes([QgsField("label", QVariant.String)])
    layer.updateFields()
    feature.setFields(layer.fields())
    feature.setGeometry(QgsGeometry.fromPoint(QgsPoint(1.0, 1.0, 0)))
    layer.addFeature(feature)
    layer.setLabelsEnabled(True)
    feature.setAttribute("label", "Test Label")
    settings = QgsPalLayerSettings()
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.updateFeature(feature)
    result = OpenInventor.get_labels(layer)
    assert len(result) == 1
    assert result[0].text() == "Test Label"
    assert result[0].point().x() == 1.0
    assert result[0].point().y() == 1.0
