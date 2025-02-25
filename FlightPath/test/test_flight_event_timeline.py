# pylint: disable=missing-docstring
# pylint: disable=redefined-outer-name
# pylint: disable=unused-argument

import numpy as np
import pytest
from qgis.core import QgsVectorLayer
from qgis.PyQt.QtTest import QSignalSpy
from qgis.PyQt.QtGui import QMouseEvent, QColor, QBrush, QWheelEvent
from qgis.PyQt.QtCore import Qt, QEvent, QPoint, QPointF
from FlightPath.Widgets.FlightEventTimeline import FlightEventTimeline, TimelineView
from FlightPath.FlightEvent import FlightEvent
from FlightPath import FlightPath
from Units import Velocity


@pytest.fixture
def sample_path():
    yield FlightPath(initial_position=np.array([[0], [0], [0]]), initial_velocity=Velocity(150))


@pytest.fixture
def sample_event():
    yield FlightEvent(0, 100)


@pytest.fixture
def concuring_sample_event():
    yield FlightEvent(100, 200)


@pytest.fixture
def sample_timeline():
    yield FlightEventTimeline()


@pytest.fixture
def valid_layer():
    yield QgsVectorLayer("LineString", "layer1", "memory")


@pytest.fixture
def valid_timeline(sample_timeline, sample_event, sample_path, valid_layer):
    sample_timeline.set_current_id(valid_layer.id())
    sample_timeline.add_path(sample_path)
    sample_timeline.add_event(sample_event)
    yield sample_timeline


@pytest.fixture
def valid_timeline_two_events(sample_timeline, sample_event, concuring_sample_event, sample_path, valid_layer):
    sample_timeline.set_current_id(valid_layer.id())
    sample_timeline.add_path(sample_path)
    sample_timeline.add_event(sample_event)
    sample_timeline.add_event(concuring_sample_event)
    yield sample_timeline


def get_event_block_colors(event_block) -> tuple[QColor, QColor]:
    return event_block.active_color, event_block.active_color.darker(120)


def get_popup_brush(popup_event_block):
    return popup_event_block.active_brush


def new_clickable_area(view, x: float, y: float):
    point = view.mapFromScene(x, y)
    return QMouseEvent(QEvent.MouseButtonPress, point, Qt.LeftButton, Qt.LeftButton, Qt.NoModifier)


def center_clickable_item(view, event_block):
    block_rect = event_block.boundingRect()
    block_pos = event_block.pos()
    return new_clickable_area(view,
                              block_pos.x() + block_rect.width() / 2,
                              block_pos.y() + block_rect.height() / 2
                              )


def test_flight_event_timeline_init(qapp, sample_timeline):
    assert isinstance(sample_timeline, FlightEventTimeline)


def test_flight_event_timeline_event_added_after_refresh(qapp, valid_timeline, valid_layer):
    valid_timeline.refresh(valid_layer.id())
    assert len(valid_timeline.timeline_view.scene.events) == 1


def test_flight_event_timeline_event_removed_after_refresh(qapp, valid_timeline, sample_event, valid_layer):
    valid_timeline.refresh(valid_layer.id())
    valid_timeline.remove_event(sample_event)
    assert len(valid_timeline.timeline_view.scene.events) == 1
    valid_timeline.refresh(valid_layer.id())
    assert len(valid_timeline.timeline_view.scene.events) == 0


def test_flight_event_timeline_remove_empty_event_does_nothing(qapp, valid_timeline, valid_layer):
    valid_timeline.refresh(valid_layer.id())
    assert len(valid_timeline.timeline_view.scene.events) == 1
    valid_timeline.remove_event(None)
    valid_timeline.refresh(valid_layer.id())
    assert len(valid_timeline.timeline_view.scene.events) == 1


def test_flight_event_timeline_remove_non_existent_event_does_nothing(qapp, valid_timeline, valid_layer):
    valid_timeline.remove_event(FlightEvent(0, 5))
    valid_timeline.refresh(valid_layer.id())
    assert len(valid_timeline.timeline_view.scene.events) == 1


def test_flight_event_timeline_remove_event_removes_event(qapp, valid_timeline, sample_event):
    valid_timeline.remove_event(sample_event)
    valid_timeline.refresh("layer1")
    assert len(valid_timeline.timeline_view.scene.events) == 0


def test_flight_event_timeline_add_event_without_path_does_nothing(qapp, sample_timeline, sample_event):
    sample_timeline.add_event(sample_event)
    assert len(sample_timeline.timeline_view.scene.events) == 0


def test_flight_event_timeline_render_empty_path_does_nothing(qapp, sample_timeline):
    layer = QgsVectorLayer("LineString", "layer1", "memory")

    sample_timeline.render(layer)
    provider = layer.dataProvider()
    assert provider is not None
    assert provider.featureCount() == 0


def test_flight_event_timeline_render_invalid_layer_does_nothing(qapp, sample_timeline):
    layer = QgsVectorLayer("Boo", "layer1", "foo")

    assert not layer.isValid()
    sample_timeline.render(layer)


def test_flight_event_timeline_render_path_with_no_events_renders_t0(qapp, sample_timeline, sample_path, valid_layer):

    sample_timeline.set_current_id(valid_layer.id())
    sample_timeline.add_path(sample_path)
    sample_timeline.render(valid_layer)
    assert valid_layer.dataProvider().featureCount() == 2


def test_flight_event_timeline_render_path_with_events_renders_events(qapp, valid_timeline, valid_layer):

    valid_timeline.refresh(valid_layer.id())
    valid_timeline.render(valid_layer)
    assert valid_layer.dataProvider().featureCount() == 17


def test_timeline_event_click_changes_color(qapp, valid_timeline, valid_layer, sample_path):
    # Setup
    valid_timeline.refresh(valid_layer.id())

    assert valid_timeline.path() == sample_path

    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]
    initial_color, expected_color = get_event_block_colors(event_block)

    # Simulate selection
    event_block.toggle_selected()
    assert event_block.active_color == expected_color

    # Simulate deselection
    event_block.toggle_selected()
    assert event_block.active_color == initial_color


def test_timeline_view_event_click_emits_event_selected_none(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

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


def test_timeline_view_event_click_outside_deselects_all_events(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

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


def test_timeline_event_hover_(qapp, valid_timeline, valid_layer, sample_path):
    # Setup
    valid_timeline.refresh(valid_layer.id())

    assert valid_timeline.path() == sample_path

    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]
    initial_color, expected_color = get_event_block_colors(event_block)

    # Simulate selection
    event_block.toggle_selected()
    assert event_block.active_color == expected_color

    # Simulate deselection
    event_block.toggle_selected()
    assert event_block.active_color == initial_color


def test_timeline_view_event_click_on_left_hover_emits_signal_eventAddEventBefore(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

    # Simulate selection
    spy = QSignalSpy(view.eventAddEventBefore)
    view.mouseReleaseEvent(
        center_clickable_item(view, event_block.left_hover)
    )
    assert len(spy) == 1
    assert spy[0][0] is event_block.event
    assert not event_block.selected


def test_timeline_view_event_click_on_right_hover_emits_signal_eventAddEventBefore(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

    # Simulate selection
    spy = QSignalSpy(view.eventAddEventBefore)
    view.mouseReleaseEvent(
        center_clickable_item(view, event_block.right_hover)
    )
    assert len(spy) == 1
    assert spy[0][0] is event_block.event
    assert not event_block.selected


def test_timeline_view_event_hover_left_popup_shows_popup(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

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


def test_timeline_view_event_hover_right_popup_hover_popup(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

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


def test_timeline_view_event_hover_left_popup_leave(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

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


def test_timeline_view_event_hover_right_popup_leave(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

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


def test_timeline_view_event_scoll_resizes_event(qapp, valid_timeline, valid_layer):
    # Setup
    valid_timeline.refresh(valid_layer.id())
    view = valid_timeline.timeline_view
    event_block = view.scene.events[0]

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


def test_timeline_view_event_scroll_position(qapp, valid_timeline_two_events, valid_layer):
    # Setup
    valid_timeline_two_events.refresh(valid_layer.id())
    view = valid_timeline_two_events.timeline_view
    event_block = view.scene.events[0]
    event_block2 = view.scene.events[1]

    xpos_before_scroll = event_block.boundingRect().x()
    width_before_scroll = event_block.boundingRect().width()
    xpos2_before_scroll = event_block2.boundingRect().x()

    overlap_length = len(view.scene.events)-1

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
