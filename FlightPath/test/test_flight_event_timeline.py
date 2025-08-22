# pylint: disable=missing-docstring
# pylint: disable=redefined-outer-name
# pylint: disable=unused-argument

import numpy as np
import pytest
from FlightPath.Widgets import FlightEventBlock
from qgis.core import QgsVectorLayer
from qgis.PyQt.QtTest import QSignalSpy
from qgis.PyQt.QtGui import QMouseEvent, QColor, QBrush, QWheelEvent
from qgis.PyQt.QtCore import Qt, QEvent, QPoint, QPointF
from FlightPath.Widgets.FlightEventTimeline import FlightEventTimeline, TimelineView
from FlightPath.Widgets.FlightEventBlock import FlightEventBlock
from FlightPath.FlightEvent import FlightEvent
from FlightPath import FlightPath
from Units import Velocity
from FlightPath.FlightPathHandler import FlightPathHandler
from FlightPath.CurveDrawingTool import CurveDrawingTool

import mock
from qgis.PyQt.QtWidgets import QMainWindow
from qgis.PyQt.QtCore import QSize
from qgis.gui import QgisInterface, QgsMapCanvas


@pytest.fixture
def sample_path() -> FlightPath:
    return FlightPath(initial_position=np.array(
        [[0], [0], [0]]), initial_velocity=Velocity(150))


@pytest.fixture
def sample_empty_path_handler(sample_path: FlightPath, valid_layer: QgsVectorLayer) -> FlightPathHandler:
    h = FlightPathHandler()
    h.add_path(valid_layer.id(), sample_path)
    return h


@pytest.fixture
def sample_path_handler(sample_event: FlightEvent, sample_path: FlightPath, valid_layer: QgsVectorLayer) -> FlightPathHandler:
    h = FlightPathHandler()
    h.add_path(valid_layer.id(), sample_path)
    h.add_event(valid_layer.id(), sample_event)
    return h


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
def sample_event() -> FlightEvent:
    return FlightEvent(0, 100)


@pytest.fixture
def concurring_sample_event() -> FlightEvent:
    return FlightEvent(100, 200)


@pytest.fixture
def sample_timeline() -> FlightEventTimeline:
    return FlightEventTimeline()


@pytest.fixture
def valid_layer() -> QgsVectorLayer:
    return QgsVectorLayer("LineString", "layer1", "memory")


@pytest.fixture
def valid_timeline(sample_timeline: FlightEventTimeline, valid_layer: QgsVectorLayer, sample_path_handler: FlightPathHandler) -> FlightEventTimeline:
    sample_timeline.render(valid_layer.id(),
                           sample_path_handler.paths(valid_layer.id()))
    return sample_timeline


@pytest.fixture
def valid_timeline_two_events(concurring_sample_event: FlightEvent, valid_layer: QgsVectorLayer, sample_path_handler: FlightPathHandler, sample_timeline: FlightEventTimeline) -> FlightEventTimeline:
    sample_path_handler.add_event(valid_layer.id(), concurring_sample_event)
    sample_timeline.render(valid_layer.id(),
                           sample_path_handler.paths(valid_layer.id()))
    return sample_timeline


def get_event_block_colors(event_block) -> tuple[QColor, QColor]:
    return event_block.active_color, event_block.active_color.darker(120)


def get_popup_brush(popup_event_block):
    return popup_event_block.active_brush


def new_clickable_area(view, x: float, y: float):
    point = view.mapFromScene(x, y)
    return QMouseEvent(QEvent.MouseButtonPress, point, Qt.LeftButton, Qt.LeftButton, Qt.NoModifier)


def center_clickable_item(view: TimelineView, event_block: FlightEventBlock):
    center_block = event_block.boundingRect().center()
    return new_clickable_area(view,
                              center_block.x(),
                              center_block.y()
                              )


def test_flight_event_timeline_init(qapp, sample_timeline):
    assert isinstance(sample_timeline, FlightEventTimeline)


def test_flight_event_timeline_event_added_after_refresh(qapp, valid_layer: QgsVectorLayer, valid_timeline: FlightEventTimeline, sample_path_handler: FlightPathHandler):
    assert len(valid_timeline.timeline_view.events()) == 1
    assert len(sample_path_handler.path(valid_layer.id())) == len(
        valid_timeline.timeline_view.events())


def test_flight_event_timeline_event_removed_after_refresh(qapp,  valid_layer: QgsVectorLayer, valid_timeline: FlightEventTimeline, sample_event: FlightEvent, sample_path_handler: FlightPathHandler):
    sample_path_handler.remove_event(valid_layer.id(), sample_event)
    assert len(valid_timeline.timeline_view.events()) == 1
    valid_timeline.render(valid_layer.id(),
                          sample_path_handler.paths(valid_layer.id()))
    assert len(valid_timeline.timeline_view.events()) == 1


def test_flight_event_timeline_remove_empty_event_does_nothing(qapp,  valid_layer: QgsVectorLayer, valid_timeline: FlightEventTimeline, sample_path_handler: FlightPathHandler):
    assert len(valid_timeline.timeline_view.events()) == 1
    sample_path_handler.remove_event(valid_layer.id(), None)
    valid_timeline.render(valid_layer.id(),
                          sample_path_handler.paths(valid_layer.id()))
    assert len(valid_timeline.timeline_view.events()) == 1


def test_flight_event_timeline_remove_non_existent_event_does_nothing(qapp, valid_layer: QgsVectorLayer, valid_timeline: FlightEventTimeline, sample_path_handler: FlightPathHandler):
    sample_path_handler.remove_event(valid_layer.id(), FlightEvent(0, 5))
    valid_timeline.render(valid_layer.id(),
                          sample_path_handler.paths(valid_layer.id()))
    assert len(valid_timeline.timeline_view.events()) == 1


def test_flight_event_timeline_remove_event_removes_event(qapp, valid_layer: QgsVectorLayer, valid_timeline: FlightEventTimeline, sample_event: FlightEvent, sample_path_handler: FlightPathHandler):
    sample_path_handler.remove_event(valid_layer.id(), sample_event)
    valid_timeline.render(valid_layer.id(),
                          sample_path_handler.paths(valid_layer.id()))
    assert len(valid_timeline.timeline_view.events()) == 1


def test_flight_event_timeline_render_empty_path_does_nothing(qapp, valid_layer: QgsVectorLayer, sample_timeline: FlightEventTimeline, sample_empty_path_handler: FlightPathHandler):
    sample_timeline.render(valid_layer.id(),
                           sample_empty_path_handler.paths(valid_layer.id()))
    assert len(sample_timeline.timeline_view.events()) == 1


def test_timeline_event_click_changes_color(qapp, valid_layer: QgsVectorLayer, valid_timeline: FlightEventTimeline, sample_path_handler: FlightPathHandler, sample_path: FlightPath, sample_event: FlightEvent):
    # Setup
    valid_timeline.render(valid_layer.id(),
                          sample_path_handler.paths(valid_layer.id()))

    assert sample_path_handler.path(valid_layer.id()) == sample_path

    view = valid_timeline.timeline_view
    event_block = view.events()[0]
    assert event_block.event == sample_event
    initial_color, expected_color = get_event_block_colors(event_block)

    # Simulate selection
    event_block.toggle_selected()
    assert event_block.active_color == expected_color

    # Simulate deselection
    event_block.toggle_selected()
    assert event_block.active_color == initial_color


def test_timeline_view_event_click_emits_event_selected_none(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    initial_color, _ = get_event_block_colors(event_block)

    # Simulate selection
    spy = QSignalSpy(view.eventSelectionChanged)
    view.mouseReleaseEvent(
        new_clickable_area(view, 100, 100)
    )
    assert len(spy) == 1
    assert spy[0][0] is None
    assert not event_block.selected
    assert event_block.active_color == initial_color


def test_timeline_view_event_click_outside_deselects_all_events(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    initial_color, expected_color = get_event_block_colors(event_block)

    # Simulate selection
    spy = QSignalSpy(view.eventSelectionChanged)
    view.mouseReleaseEvent(
        center_clickable_item(view, event_block)
    )
    assert len(spy) == 1
    assert spy[0][0] == event_block.event
    assert event_block.selected
    assert event_block.active_color == expected_color
    # Simulate deselection
    view.mouseReleaseEvent(
        new_clickable_area(view, 100, 100)
    )
    assert len(spy) == 2
    assert spy[1][0] is None
    assert not event_block.selected
    assert event_block.active_color == initial_color


def test_timeline_view_event_click_on_left_hover_emits_signal_eventAddEventBefore(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    # Simulate selection
    spy = QSignalSpy(view.eventAddEventBefore)
    view.mouseReleaseEvent(
        center_clickable_item(view, event_block.left_hover)
    )
    assert len(spy) == 1
    assert spy[0][0] is event_block.event
    assert not event_block.selected


def test_timeline_view_event_click_on_right_hover_emits_signal_eventAddEventAfter(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    # Simulate selection
    spy = QSignalSpy(view.eventAddEventAfter)
    view.mouseReleaseEvent(
        center_clickable_item(view, event_block.right_hover)
    )
    assert len(spy) == 1
    assert spy[0][0] is event_block.event
    assert not event_block.selected


def test_timeline_view_event_hover_left_popup_shows_popup(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    assert event_block.left_hover.isVisible()
    assert not event_block.left_hover.svg_item.isVisible()
    assert get_popup_brush(
        event_block.left_hover) == QBrush(QColor(0, 0, 0, 0))

    # Simulate hovering over event
    event_block.left_hover.hoverEnterEvent(None)
    assert event_block.left_hover.isVisible()
    assert event_block.left_hover.svg_item.isVisible()
    assert get_popup_brush(event_block.left_hover) == QBrush(
        event_block.left_hover.gradient)


def test_timeline_view_event_hover_right_popup_hover_popup(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    assert event_block.right_hover.isVisible()
    assert not event_block.right_hover.svg_item.isVisible()
    assert get_popup_brush(event_block.right_hover) == QBrush(
        QColor(0, 0, 0, 0))  # Brush set to "invincible"

    # Simulate hovering over event
    event_block.right_hover.hoverEnterEvent(None)
    assert event_block.right_hover.isVisible()
    assert event_block.right_hover.svg_item.isVisible()
    assert get_popup_brush(event_block.right_hover) == QBrush(
        event_block.right_hover.gradient)


def test_timeline_view_event_hover_left_popup_leave(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    # Simulate hovering over event
    event_block.left_hover.hoverEnterEvent(None)
    assert event_block.left_hover.isVisible()
    assert event_block.left_hover.svg_item.isVisible()
    assert get_popup_brush(event_block.left_hover) == QBrush(
        event_block.left_hover.gradient)

    # Simulate leaving hovering
    event_block.left_hover.hoverLeaveEvent(None)
    assert event_block.left_hover.isVisible()
    assert not event_block.left_hover.svg_item.isVisible()
    assert get_popup_brush(
        event_block.left_hover) == QBrush(QColor(0, 0, 0, 0))


def test_timeline_view_event_hover_right_popup_leave(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    # Simulate hovering over event
    event_block.right_hover.hoverEnterEvent(None)
    assert event_block.right_hover.isVisible()
    assert event_block.right_hover.svg_item.isVisible()
    assert get_popup_brush(event_block.right_hover) == QBrush(
        event_block.right_hover.gradient)

    # Simulate leaving hovering
    event_block.right_hover.hoverLeaveEvent(None)
    assert event_block.right_hover.isVisible()
    assert not event_block.right_hover.svg_item.isVisible()
    assert get_popup_brush(
        event_block.right_hover) == QBrush(QColor(0, 0, 0, 0))


def test_timeline_view_event_scoll_resizes_event(qapp, valid_timeline: FlightEventTimeline):
    # Setup
    view = valid_timeline.timeline_view
    event_block = view.events()[0]

    width_before_scroll = event_block.boundingRect().width()
    height_before_scroll = event_block.boundingRect().height()

    view.wheelEvent(QWheelEvent(QPointF(0, 0),
                                QPointF(0, 0),
                                QPoint(0, 0),
                                QPoint(0, 1),
                                Qt.NoButton,
                                Qt.ControlModifier,
                                Qt.ScrollUpdate,
                                False))
    width_after_scroll = event_block.boundingRect().width()
    height_after_scroll = event_block.boundingRect().height()
    expected_width_after_scroll = TimelineView.ZOOM_STEP_SIZE * width_before_scroll

    assert width_after_scroll > width_before_scroll
    assert width_after_scroll == pytest.approx(
        expected_width_after_scroll, 1E-3)
    assert height_after_scroll == height_before_scroll


def test_timeline_view_event_scroll_position(qapp, valid_timeline_two_events: FlightEventTimeline, sample_event: FlightEvent, concurring_sample_event: FlightEvent):
    # Setup
    view = valid_timeline_two_events.timeline_view
    event_block = view.events()[1]
    assert event_block.event == sample_event
    event_block2 = view.events()[0]
    assert event_block2.event == concurring_sample_event

    xpos_before_scroll = event_block.boundingRect().x()
    width_before_scroll = event_block.boundingRect().width()
    xpos2_before_scroll = event_block2.boundingRect().x()

    overlap_length = len(view.events())-1

    assert xpos2_before_scroll == pytest.approx(
        xpos_before_scroll + width_before_scroll-overlap_length)

    view.wheelEvent(QWheelEvent(QPointF(0, 0),
                                QPointF(0, 0),
                                QPoint(0, 0),
                                QPoint(0, 1),
                                Qt.NoButton,
                                Qt.ControlModifier,
                                Qt.ScrollUpdate,
                                False))
    xpos_after_scroll = event_block.boundingRect().x()
    width_after_scroll = event_block.boundingRect().width()
    xpos2_after_scroll = event_block2.boundingRect().x()

    # End of event is moved after scroll
    assert xpos_after_scroll == xpos_before_scroll  # First event xpos stays the same
    assert xpos2_after_scroll > xpos2_before_scroll  # Second event xpos has moved
    assert xpos2_after_scroll == pytest.approx(
        xpos_after_scroll + width_after_scroll-overlap_length)


def test_timeline_view_event_pan_right_with__positive_scroll(qapp, valid_timeline: FlightEventTimeline, sample_event: FlightEvent):
    # Setup
    view = valid_timeline.timeline_view
    scroll_value_before = view.horizontalScrollBar().value()

    view.wheelEvent(QWheelEvent(QPointF(0, 0),
                                QPointF(0, 0),
                                QPoint(0, 0),
                                QPoint(0, 1),
                                Qt.NoButton,
                                Qt.NoModifier,
                                Qt.ScrollUpdate,
                                False))

    scroll_value_after = view.horizontalScrollBar().value()

    # End of event is moved after pan
    assert scroll_value_after == pytest.approx(
        scroll_value_before - TimelineView.PAN_WIDTH)


def test_timeline_view_event_pan_left_with_negative_scroll(qapp, valid_timeline: FlightEventTimeline, sample_event: FlightEvent):
    # Setup
    view = valid_timeline.timeline_view
    scroll_value_before = view.horizontalScrollBar().value()

    view.wheelEvent(QWheelEvent(QPointF(0, 0),
                                QPointF(0, 0),
                                QPoint(0, 0),
                                QPoint(0, -1),
                                Qt.NoButton,
                                Qt.NoModifier,
                                Qt.ScrollUpdate,
                                False))

    scroll_value_after = view.horizontalScrollBar().value()

    # End of event is moved after pan
    assert scroll_value_after == pytest.approx(
        scroll_value_before + TimelineView.PAN_WIDTH)


def test_timeline_view_event_pan_without_events_does_not_pan(qapp, sample_timeline: FlightEventTimeline, sample_event: FlightEvent):
    # Setup
    view = sample_timeline.timeline_view
    scroll_value_before = view.horizontalScrollBar().value()

    view.wheelEvent(QWheelEvent(QPointF(0, 0),
                                QPointF(0, 0),
                                QPoint(0, 0),
                                QPoint(0, -1),
                                Qt.NoButton,
                                Qt.NoModifier,
                                Qt.ScrollUpdate,
                                False))

    scroll_value_after = view.horizontalScrollBar().value()

    # End of event is moved after pan
    assert scroll_value_before == scroll_value_after


class TestQgisInterface:
    def test_render_invalid_layer(self, qgis_iface, sample_path_handler):
        layer = QgsVectorLayer("Boo", "layer1", "foo")
        dt = CurveDrawingTool(qgis_iface, sample_path_handler)
        assert not layer.isValid()
        dt.render(layer)
        assert layer.dataProvider() is None

    def test_render_path_no_events(self, qgis_iface, valid_layer: QgsVectorLayer, sample_event, sample_path_handler: FlightPathHandler):
        sample_path_handler.remove_event(valid_layer.id(), sample_event)
        dt = CurveDrawingTool(qgis_iface, sample_path_handler)
        dt.render(valid_layer)
        assert valid_layer.dataProvider().featureCount() == 2    # type: ignore

    def test_flight_event_timeline_render_path_with_events_renders_events(self, qgis_iface, valid_layer: QgsVectorLayer, sample_path_handler: FlightPathHandler):
        dt = CurveDrawingTool(qgis_iface, sample_path_handler)
        dt.render(valid_layer)
        assert valid_layer.dataProvider().featureCount() == 16    # type: ignore
