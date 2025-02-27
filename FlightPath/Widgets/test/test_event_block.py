import pytest
from qgis.PyQt.QtGui import QColor, QBrush
from FlightPath.FlightEvent import FlightEvent
from FlightPath.Widgets.FlightEventBlock import FlightEventBlock, FlightEventPopupBlock

@pytest.fixture
def sample_event() -> FlightEvent:
    return FlightEvent(0, 100)

@pytest.fixture
def event_block(sample_event) -> FlightEventBlock:
    return FlightEventBlock(height=50,size_ratio=1,event=sample_event)

def get_event_block_colors(event_block) -> tuple[QColor, QColor]:
    return event_block.active_color, event_block.active_color.darker(120)

def get_popup_brush(popup_event_block):
    return popup_event_block.active_brush


def test_flight_event_block_select_changes_color(qapp, event_block: FlightEventBlock):
    initial_color, expected_color = get_event_block_colors(event_block)

    # Simulate selection
    event_block.toggle_selected()
    assert event_block.active_color == expected_color

    # Simulate deselection
    event_block.toggle_selected()
    assert event_block.active_color == initial_color


def test_timeline_view_event_hover_left_popup_shows_popup(qapp, event_block: FlightEventBlock):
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


def test_timeline_view_event_hover_right_popup_hover_popup(qapp, event_block: FlightEventBlock):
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


def test_timeline_view_event_hover_left_popup_leave(qapp, event_block: FlightEventBlock):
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


def test_timeline_view_event_hover_right_popup_leave(qapp, event_block: FlightEventBlock):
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


