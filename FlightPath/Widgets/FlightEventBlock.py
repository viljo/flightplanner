from enum import IntEnum
from math import degrees
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QPainter, QFontMetrics, QBrush, QLinearGradient
from qgis.PyQt.QtWidgets import QGraphicsRectItem
from qgis.PyQt.QtSvg import QGraphicsSvgItem
from ..FlightEvent import FlightEvent


class FlightEventBlock(QGraphicsRectItem):
    """A FlightEventBlock representing a FlightEvent in a table."""

    def __init__(self, height: int, size_ratio: float, event: FlightEvent, row: int = 0):
        """
        Initialize the FlightEventBlock.

        Parameters:
        row (int): The row index of the event.
        height (int): The height of the event rectangle.
        size_ratio (float): The size ratio of the event rectangle.
        event (FlightEvent): The FlightEvent to represent in the table.
        const (bool, optional): Whether the event is constant. Defaults to True.
        """
        super().__init__(event.start_time*size_ratio,
                         row, event.duration()*size_ratio, height)
        self.event = event

        self.setPen(Qt.black)
        self.pen().setWidth(2)
        self.selected = False
        self.update_color()
        self.setAcceptHoverEvents(True)
        angleStr = f" Angle: {degrees(self.event.theta):.2f}," if self.event.theta else ""
        self.tooltip = f"{self.event.duration()}s, {FlightEvent.Direction(self.event.direction)},{angleStr} Addon: {self.event.addon.option} g-force: {round(self.event.load_factor()[2][0],2)}"
        self.setToolTip(self.tooltip)

        self.popup_width = 15
        self.left_hover = FlightEventPopupBlock(
            x=event.start_time*size_ratio,
            y=0,
            width=self.popup_width,
            height=height,
            start_color=QColor(255, 255, 255, 128),
            stop_color=QColor(0, 0, 0, 0),
            parent=self,
            popup_side=FlightEventPopupBlock.PopupSide.LEFT
        )
        self.right_hover = FlightEventPopupBlock(
            x=event.duration()*size_ratio - self.popup_width,
            y=0,
            width=self.popup_width,
            height=height,
            start_color=QColor(0, 0, 0, 0),
            stop_color=QColor(255, 255, 255, 128),
            parent=self,
            popup_side=FlightEventPopupBlock.PopupSide.RIGHT
        )

        self.rounded_r = 2  # Rounding radius

    def set_selected(self, selected: bool):
        """Set the selected state of the event."""
        self.selected = selected
        self.update_color()

    def toggle_selected(self):
        """Toggle the selected state of the event."""
        self.set_selected(not self.selected)

    def update_color(self):
        """Update the color of the event based on its selected state."""
        self.active_color = QColor(
            100, 150, 255) if self.event.isActive else QColor(200, 200, 200)
        self.active_color = self.active_color.darker(
            120) if self.selected else self.active_color
        self.setBrush(self.active_color)

    def setRect(self, x, y, width, height):
        '''Sets position of self and member objects'''
        super().setRect(x, y, width, height)
        self.left_hover.setRect(x, y, self.popup_width, height)
        self.right_hover.setRect(
            x+width-self.popup_width, y, self.popup_width, height)

    def paint(self, painter, option, widget):
        """Paint the FlightEventWidget on the table.

        Args:
            painter (QPainter): The painter object.
            option (QStyleOptionGraphicsItem): The style option.
            widget (QWidget): The widget.
        """
        # pylint: disable=unused-argument
        painter.setRenderHint(QPainter.Antialiasing)
        # Set font with scaled size
        font = painter.font()
        font.setPixelSize(12)
        painter.setFont(font)

        rect = self.boundingRect()
        painter.drawRoundedRect(rect, self.rounded_r, self.rounded_r)
        painter.fillRect(rect, self.brush())
        padding: int = int(self.popup_width / 3)
        text_rect = rect.adjusted(3 * padding, padding, -padding, -padding)

        # Draw text in the center of the rectangle
        metrics = QFontMetrics(font)
        elided_text = metrics.elidedText(
            self.tooltip, Qt.ElideRight, int(text_rect.width()))
        painter.drawText(text_rect, Qt.AlignVCenter, elided_text)


class FlightEventPopupBlock(QGraphicsRectItem):
    '''Popup block for hovering'''
    class PopupSide(IntEnum):
        '''Declares which side the popup is on'''
        LEFT = 0
        RIGHT = 1

    def __init__(
        self,
        x,
        y,
        width,
        height,
        start_color,
        stop_color,
        parent,
        popup_side: PopupSide,
        svg_path='FlightPath/Widgets/plus.svg'
    ):
        super().__init__(x, y, width, height, parent)
        self.popup_side = popup_side
        # Set invincible border
        self.setPen(QColor(0, 0, 0, 0))

        # Set the default brush to invincible
        self.default_brush = QBrush(QColor(0, 0, 0, 0))
        self.active_brush = self.default_brush

        # Set colours for the gradient and make the initail gradient
        self.start_color = start_color
        self.stop_color = stop_color
        self.setBrush(self.default_brush)
        gradient = QLinearGradient(x, 0, x+width, 0)
        gradient.setColorAt(0, self.start_color)
        gradient.setColorAt(1, self.stop_color)
        self.gradient = gradient

        # Accept hover events
        self.setAcceptHoverEvents(True)

        # Load svg image but do not show
        self.svg_path = svg_path
        self.svg_item = QGraphicsSvgItem(self.svg_path, self)
        self.svg_item.setVisible(False)  # Initially hide the SVG

    def hoverEnterEvent(self, event):
        '''Sets the active brush to gradient and shows the svg item'''
        self.active_brush = QBrush(self.gradient)  # Update brush to gradient
        self.setBrush(self.active_brush)
        self.svg_item.setVisible(True)  # Show svg item
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        '''Set the active brush to default and hide the svg item'''
        self.active_brush = self.default_brush  # Update brush to default
        self.setBrush(self.active_brush)
        self.svg_item.setVisible(False)  # Show svg item
        super().hoverLeaveEvent(event)

    def setRect(self, x, y, width, height):
        '''Sets self to new position, updates gradient if needed, and updates position of the svg item'''
        super().setRect(x, y, width, height)
        self.setBrush(self.active_brush)
        self.svg_item.setPos(
            x, y+(-self.svg_item.boundingRect().width()+height)/2)

    def paint(self, painter, option, widget):
        """Paint the FlightEventPopupBlock on the table.

        Args:
            painter (QPainter): The painter object.
            option (QStyleOptionGraphicsItem): The style option.
            widget (QWidget): The widget.
        """
        # pylint: disable=unused-argument
        painter.setRenderHint(QPainter.Antialiasing)
        # Use correct brush
        rect = self.boundingRect()
        if not self.active_brush == self.default_brush:
            self.gradient.setStart(rect.x(), 0)
            self.gradient.setFinalStop(rect.x()+rect.width(), 0)
            self.active_brush = QBrush(self.gradient)
        self.setBrush(self.active_brush)
        painter.fillRect(rect, self.brush())


class FlightEventT0Marker(FlightEventBlock):
    """
    A QGraphicsItem representing a marker at the start of a flight event."

    """

    def __init__(self, height: int, row: int = 0, parent=None):
        """
        Initialize the FlightEventT0Marker.
        Args:
            x (int): The x-coordinate of the marker.
            parent (QGraphicsItem, optional): The parent item. Defaults to None.
        """
        super().__init__(height, 1, FlightEvent(0, 1), row)
        self.tooltip = "T0"
        super().setToolTip(self.tooltip)
        self.event.end_time = 0

    def setRect(self, x, y, width, height):
        '''Sets position of self and member objects'''
        super().setRect(x, y, width, height)
        self.left_hover.setRect(x-self.popup_width, y,
                                self.popup_width, height)
        self.right_hover.setRect(
            x+width, y, self.popup_width, height)
