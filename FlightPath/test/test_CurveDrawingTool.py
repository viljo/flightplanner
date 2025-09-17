
# pylint: disable=missing-docstring
# pylint: disable=redefined-outer-name
# pylint: disable=unused-argument

import pytest
import mock
import numpy as np
from unittest.mock import patch

from qgis.core import QgsVectorLayer, QgsProject
from qgis.gui import QgisInterface, QgsMapCanvas, QgsMapMouseEvent
from qgis.PyQt.QtWidgets import QMainWindow
from qgis.PyQt.QtCore import QSize, QEvent, QPoint, Qt

from FlightPath.FlightPathHandler import FlightPathHandler
from FlightPath.FlightPath import FlightPath
from FlightPath.Widgets.FlightEventTimeline import FlightEventTimeline
from FlightPath.CurveDrawingTool import CurveDrawingTool
from Units.Velocity import Velocity


@pytest.fixture(scope="session")
def qgis_iface(qapp):
    """Get the QGIS interface."""
    my_iface = mock.Mock(spec=QgisInterface)

    my_iface.mainWindow.return_value = QMainWindow()

    canvas = QgsMapCanvas(my_iface.mainWindow())
    canvas.resize(QSize(400, 400))
    my_iface.mapCanvas.return_value = canvas
    yield my_iface


@pytest.fixture
def valid_layer() -> QgsVectorLayer:
    layer = QgsVectorLayer("LineString?crs=epsg:4326", "layer1", "memory")
    QgsProject.instance().addMapLayer(layer)
    return layer


@pytest.fixture
def qgis_iface_with_layer(qgis_iface, valid_layer):
    canvas = qgis_iface.mapCanvas()
    canvas.setCurrentLayer(valid_layer)
    return qgis_iface


@pytest.fixture
def sample_flight_path() -> FlightPath:
    return FlightPath(initial_position=np.array([[0], [0], [0]]),
                      initial_velocity=Velocity(150))


@pytest.fixture
def sample_path_handler(valid_layer: QgsVectorLayer, sample_flight_path: FlightPath) -> FlightPathHandler:
    handler = FlightPathHandler()
    handler.add_path(valid_layer.id(), sample_flight_path)
    return handler


@pytest.fixture
def sample_timeline() -> FlightEventTimeline:
    return FlightEventTimeline()


@pytest.fixture
def sample_mouse_event(qgis_iface_with_layer) -> QgsMapMouseEvent:
    canvas = qgis_iface_with_layer.mapCanvas()
    return QgsMapMouseEvent(mapCanvas=canvas, type=QEvent.Type.MouseButtonPress, pos=QPoint(0, 0), button=Qt.LeftButton)


@pytest.fixture
def sample_CurveDrawingTool(qgis_iface_with_layer, sample_path_handler, sample_timeline) -> CurveDrawingTool:
    return CurveDrawingTool(iface=qgis_iface_with_layer, handler=sample_path_handler, timeline=sample_timeline)


def test_canvasPressEvent_connect_signals_once(sample_CurveDrawingTool, sample_mouse_event):
    # Initialize the tool
    assert sample_CurveDrawingTool.is_signals_connected is False
    sample_CurveDrawingTool.canvasPressEvent(e=sample_mouse_event)
    assert sample_CurveDrawingTool.is_signals_connected is True

    # Second call does not change state of is_signals connected
    sample_CurveDrawingTool.canvasPressEvent(e=sample_mouse_event)
    assert sample_CurveDrawingTool.is_signals_connected is True


def test_set_current_layer_calls_timeline_render_once(qgis_iface, sample_path_handler, sample_timeline, valid_layer):
    with patch.object(sample_timeline, 'render') as mock_render:
        # Initialize the tool
        tool = CurveDrawingTool(
            iface=qgis_iface, handler=sample_path_handler, timeline=sample_timeline)

        # Simulate setting the current layer
        tool._CurveDrawingTool__set_current_layer(valid_layer)

        # Assert timeline.render was called only once
        mock_render.assert_called_once()
