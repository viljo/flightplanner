from math import degrees
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QPainter, QFontMetrics
from qgis.PyQt.QtWidgets import QGraphicsRectItem
from ..FlightEvent import FlightEvent

class FlightEventBlock(QGraphicsRectItem):
    """A FlightEventBlock representing a FlightEvent in a table."""

    def __init__(self, height: int, size_ratio: float, event: FlightEvent, const: bool = True):
        """
        Initialize the FlightEventBlock.

        Parameters:
        row (int): The row index of the event.
        height (int): The height of the event rectangle.
        size_ratio (float): The size ratio of the event rectangle.
        event (FlightEvent): The FlightEvent to represent in the table.
        const (bool, optional): Whether the event is constant. Defaults to True.
        """
        super().__init__(event.start_time*size_ratio, 0, event.duration()*size_ratio, height)
        self.event = event
        self.const = const

        self.setPen(Qt.black)
        self.pen().setWidth(1)
        self.selected = False
        self.update_color()
        self.setAcceptHoverEvents(True)
        angleStr = f" Angle: {degrees(self.event.theta):.2f}," if self.event.theta else ""
        self.tooltip = f"Start: {self.event.start_time}, End: {self.event.end_time}, Direction: {self.event.direction},{angleStr} Addon: {self.event.addon.option}"
        self.setToolTip(self.tooltip)

    def set_selected(self, selected: bool):
        """Set the selected state of the event."""
        self.selected = selected
        self.update_color()

    def toggle_selected(self):
        """Toggle the selected state of the event."""
        self.set_selected(not self.selected)

    def update_color(self):
        """Update the color of the event based on its selected state."""
        self.active_color = QColor(100, 150, 255) if self.event.isActive else QColor(200, 200, 200)
        self.active_color = self.active_color.darker(120) if self.selected else self.active_color
        self.setBrush(self.active_color)

    def paint(self, painter, option, widget):
        """Paint the FlightEventWidget on the table.

        Args:
            painter (QPainter): The painter object.
            option (QStyleOptionGraphicsItem): The style option.
            widget (QWidget): The widget.
        """
        painter.setRenderHint(QPainter.Antialiasing)
        # Set font with scaled size
        font = painter.font()
        font.setPixelSize(12)
        painter.setFont(font)

        rect = self.boundingRect()
        painter.drawRoundedRect(rect, 1, 1)
        painter.fillRect(rect, self.brush())
        padding = 5
        text_rect = rect.adjusted(padding, padding, -padding, -padding)

        # Draw text in the center of the rectangle
        metrics = QFontMetrics(font)
        elided_text = metrics.elidedText(self.tooltip, Qt.ElideRight, int(text_rect.width()))
        painter.drawText(text_rect, Qt.AlignVCenter, elided_text)
