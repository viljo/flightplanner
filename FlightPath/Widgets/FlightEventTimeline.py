import math
from qgis.PyQt.QtGui import (QPainter,
                             QWheelEvent,
                             QMouseEvent,
                             QColor,
                             QPen
                             )
from qgis.PyQt.QtCore import (Qt,
                              pyqtSignal,
                              QRectF
                              )
from qgis.PyQt.QtWidgets import (QGraphicsView,
                                 QGraphicsScene
                                 )
from qgis.PyQt.QtSvg import QGraphicsSvgItem
from qgis.core import (Qgis
                       )
from qgis.gui import QgsDockWidget
from FlightPath import FlightPath, FlightEvent
from FlightPath.Widgets.FlightEventBlock import FlightEventBlock, FlightEventPopupBlock, FlightEventT0Marker


class TimelineScene(QGraphicsScene):
    """A QGraphicsScene that draws a grid and handles events."""
    GRID_SIZE = 30

    def __init__(self, initial_grid_size=GRID_SIZE):
        """Initialize the scene with a grid.

        Args:
            initial_grid_size (int, optional): Initial grid size in seconds. Defaults to 10.
        """

        super().__init__()
        self.grid_width = initial_grid_size * \
            5  # Base grid size (initial value)
        self.grid_height = initial_grid_size  # Initial height of the grid
        self.minimal_grid_width = initial_grid_size

    def drawBackground(self, painter: QPainter, rect: QRectF):
        """Draw grid and tick marks in the background of the scene."""
        # Set up pens
        grid_pen = QPen(QColor(200, 200, 200, 125))  # Light gray for grid
        tick_pen = QPen(QColor(100, 100, 100))       # Darker for ticks

        # Find t0 position
        t0_x = None
        for item in self.events():
            if item.event.start_time == 0:
                t0_x = item.rect().x()
                break

        if t0_x is None:
            t0_x = rect.center().x()

        rect_top = int(rect.top())
        rect_bottom = int(rect.bottom())
        rect_left = int(rect.left())
        rect_right = int(rect.right())

        # Draw tick marks at the top
        painter.setPen(tick_pen)
        tick_height = 30
        text_height = 15

        # Calculate visible time range
        max_steps = max(int((t0_x - rect_left) / self.grid_width),
                        int((rect_right - t0_x) / self.grid_width))

        # Draw center line and t0 label
        painter.drawLine(int(t0_x), rect_top, int(t0_x), rect_bottom)
        painter.drawText(int(t0_x) - 25, rect_top + text_height, "0s")

        # Draw major ticks and labels
        for step in range(1, max_steps + 1):
            # Left side ticks
            x_left = t0_x - (step * self.grid_width)
            painter.drawLine(int(x_left), rect_top, int(
                x_left), rect_top + tick_height)
            painter.drawText(int(x_left) - 25, rect_top +
                             text_height, f"-{step * self.GRID_SIZE}s")

            # Right side ticks
            x_right = t0_x + (step * self.grid_width)
            painter.drawLine(int(x_right), rect_top, int(
                x_right), rect_top + tick_height)
            painter.drawText(int(x_right) - 25, rect_top +
                             text_height, f"{step * self.GRID_SIZE}s")

            # Minor ticks between major ticks
            for j in range(1, 3):
                minor_left = x_left + (self.grid_width * j / 3)
                minor_right = x_right - (self.grid_width * j / 3)
                painter.drawLine(int(minor_left), rect_top + tick_height - 5,
                                 int(minor_left), rect_top + tick_height)
                painter.drawLine(int(minor_right), rect_top + tick_height - 5,
                                 int(minor_right), rect_top + tick_height)

        # Draw grid
        painter.setPen(grid_pen)
        # Vertical grid lines
        for step in range(1, max_steps + 1):
            x_left = t0_x - (step * self.grid_width)
            x_right = t0_x + (step * self.grid_width)
            painter.drawLine(int(x_left), rect_top +
                             tick_height, int(x_left), rect_bottom)
            painter.drawLine(int(x_right), rect_top +
                             tick_height, int(x_right), rect_bottom)

        # Horizontal grid lines
        top = rect_top + tick_height - (rect_top % self.grid_height)
        for y in range(top, rect_bottom, self.grid_height):
            painter.drawLine(rect_left, y, rect_right, y)

    def setGridSize(self, grid_size: int):
        """Update the grid size based on zoom level.
        Args:
            grid_size (int): The new grid size.
        """
        self.grid_width = grid_size
        self.update()  # Redraw the scene to reflect the new grid size

    def addEvent(self, event: FlightEventBlock):
        """Add an event to the scene."""
        self.addItem(event)

    def removeEvent(self, event: FlightEventBlock):
        """Remove an event from the scene."""
        self.removeItem(event)

    def events(self) -> list[FlightEventBlock]:
        """Return a list of all events in the scene."""
        return [item for item in self.items() if isinstance(item, FlightEventBlock)]


class TimelineView(QGraphicsView):
    """TimelineView class for displaying the timeline."""

    ZOOM_STEP_SIZE = 1.1  # Scale factor for zoom in/out
    MAX_ZOOM = 75.0
    MIN_ZOOM = 1.0
    PAN_WIDTH = 30
    DEFAULT_ZOOM = 5.0
    eventSelectionChanged = pyqtSignal(object)
    eventAddEventBefore = pyqtSignal(FlightEvent)
    eventAddEventAfter = pyqtSignal(FlightEvent)

    def __init__(self):
        """Initialize the TimelineView."""
        super().__init__()
        self.scene: TimelineScene = TimelineScene(TimelineScene.GRID_SIZE)
        self.setScene(self.scene)
        self.setSceneRect(0, 0, 2000, self.sceneRect().height())
        self.setRenderHint(QPainter.Antialiasing)

        # Enable horizontal scroll only
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        # Pan and zoom factors
        self.zoom_factor = self.DEFAULT_ZOOM

        self.auto_scale()

    def clear(self):
        """Clear the timeline view."""
        self.scene.clear()
        self.scene.update()

    def events(self) -> list[FlightEventBlock]:
        """Return a list of all events in the timeline."""
        return self.scene.events()

    def wheelEvent(self, event: QWheelEvent):
        """Handle wheelEvent.

        Inherited from QGraphicsView
        """
        # Determine zoom direction and calculate new zoom factor
        scroll_is_positive = event.angleDelta().y() > 0
        ctrl_pressed = event.modifiers() & Qt.ControlModifier

        if ctrl_pressed:
            zoom_change = self.ZOOM_STEP_SIZE if scroll_is_positive else 1 / self.ZOOM_STEP_SIZE
            new_zoom_factor = self.zoom_factor * zoom_change

            # Clamp the zoom factor to valid range
            new_zoom_factor = max(self.MIN_ZOOM, min(
                self.MAX_ZOOM, new_zoom_factor))

            # Only update if zoom actually changed
            if self.scene.grid_width * zoom_change > self.scene.minimal_grid_width:
                self.zoom_factor = new_zoom_factor
                self.scene.setGridSize(
                    int(self.scene.grid_width * zoom_change))
                self.auto_scale(False)

        else:
            if not self.events():
                return
            currentPosition = self.horizontalScrollBar().value()
            self.horizontalScrollBar().setValue(
                currentPosition - self.PAN_WIDTH if scroll_is_positive else currentPosition + self.PAN_WIDTH)
            self.update()

    def auto_scale(self, center_on_t0: bool = True):
        """Automatically scale view to fit all clips in the visible area."""
        t0_pos = self.sceneRect().center()
        if not self.events():
            self.centerOn(t0_pos)
            return

        # Resize each event widget
        width_per_unit = self.scene.grid_width / TimelineScene.GRID_SIZE
        for event_widget in self.events():
            start_x = event_widget.event.start_time * width_per_unit + t0_pos.x()
            width = event_widget.event.duration() * width_per_unit
            event_widget.setRect(
                start_x, 0, width, event_widget.rect().height())
            if event_widget.event.start_time == 0:
                t0_pos = event_widget.rect().bottomLeft()

        if center_on_t0:
            self.centerOn(t0_pos)
        self.scene.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        """
        TODO:Change name from event to mouse_event
        Handles click events for timeline view.

        Checks what type of object has been clicked and sends corresponding signal.
        """
        item = self.itemAt(event.pos())
        if item and isinstance(item, FlightEventPopupBlock | QGraphicsSvgItem):
            # Use temp variable to ensure this_item is always of type FlightEventPopupBlock
            this_item = item
            if isinstance(item, QGraphicsSvgItem):
                this_item = item.parentItem()

            # Deselect event if it is selected
            for e in self.events():
                e.set_selected(False)
            self.eventSelectionChanged.emit(None)

            if this_item.popup_side == FlightEventPopupBlock.PopupSide.LEFT:
                self.eventAddEventBefore.emit(this_item.parentItem().event)
            if this_item.popup_side == FlightEventPopupBlock.PopupSide.RIGHT:
                self.eventAddEventAfter.emit(this_item.parentItem().event)

        elif item and isinstance(item, FlightEventBlock):
            # Deselect all other events, except item
            for ev in self.events():
                if ev == item:
                    continue
                ev.set_selected(False)
            # Select event
            item.toggle_selected()
            if item.selected:
                self.eventSelectionChanged.emit(item.event)
            else:
                self.eventSelectionChanged.emit(None)
        else:
            for e in self.events():
                e.set_selected(False)
            self.scene.update()
            self.eventSelectionChanged.emit(None)
        super().mouseReleaseEvent(event)


class FlightEventTimeline(QgsDockWidget):
    """
    The `FlightEventTimeline` displays a table of flight events.

    It provides the following functionality:
    - Initializes the UI with a table to display flight even
    - Adds new flight events to the table and updates the display.
    - Adds a rectangle to the table representing a `FlightEvent`, connecting signals for hover and click actions.
    - Refreshes the display when a flight event is modified.
    - Renders the flight path on a specified layer.
    """
    TRACK_HEIGHT = 30
    # Signal for main window to handle hover
    event_hovered = pyqtSignal(object)
    eventSelectionChanged = pyqtSignal(object)
    event_created = pyqtSignal(int)  # emit start time of a new event
    path_changed = pyqtSignal(FlightPath)
    time_range_changed = pyqtSignal(int)
    log_message = pyqtSignal(Qgis.MessageLevel, str)
    eventAddEventBefore = pyqtSignal(FlightEvent)
    eventAddEventAfter = pyqtSignal(FlightEvent)

    def __init__(self, parent=None):
        """
        Initialize the FlightEventTimeline.

        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__("Flight Events", parent)

        # Main widget in the docked panel
        self.timeline_view = TimelineView()
        self.setWidget(self.timeline_view)
        self.timeline_view.eventSelectionChanged.connect(
            self.__eventSelectionChanged)
        self.current_event = None

        self.timeline_view.eventAddEventBefore.connect(
            self.eventAddEventBefore)
        self.timeline_view.eventAddEventAfter.connect(self.eventAddEventAfter)

    def resizeEvent(self, event):
        """Handle resize events.

        Inherited from QgsDockWidget.
        """
        super().resizeEvent(event)
        self.timeline_view.auto_scale(False)

    def __eventSelectionChanged(self, event: FlightEvent | None):
        """
        Handle the selection of a flight event.
        """
        self.current_event = event
        self.eventSelectionChanged.emit(event)

    def select_event(self, event: FlightEvent | None):
        """
        Select a flight event.
        """
        for e in self.timeline_view.events():
            if e.event == event:
                e.set_selected(True)
            else:
                e.set_selected(False)

        self.__eventSelectionChanged(event)

    def clear(self, name: str):
        """Clear the flight events table and update the display."""
        self.render(name, [])

    def render(self, name: str, paths: list[FlightPath]):
        """
        Refresh the flight events table and update the display.

        Args:
            name (str): The name of the flight path.
        """
        self.setWindowTitle(f"Flight Events [{name}]")
        self.__refresh_table(paths)

    def __refresh_table(self, paths: list[FlightPath]):
        """Refresh the flight events table and update the display."""
        self.timeline_view.clear()
        if not paths or not paths[0]:
            self.__add_t0_marker()
        else:
            for row, path in enumerate(paths):
                path_duration = path.duration()
                for event in path:
                    self.__add_event_rectangle(row, event, path_duration)
        self.timeline_view.auto_scale()

    def __add_event_rectangle(self, row: int, event: FlightEvent, duration: int):
        """
        Add a rectangle to the table representing a FlightEvent.

        Parameters:
        row (int): The row index to insert the event rectangle.
        event (FlightEvent): The FlightEvent to represent in the table.
        const (bool, optional): Whether the event is constant. Defaults to False.
        """
        duration_ratio = event.duration()/duration
        event_widget = FlightEventBlock(
            self.TRACK_HEIGHT, duration_ratio, event, row)
        self.timeline_view.scene.addEvent(event_widget)

    def __add_t0_marker(self):
        """Add a marker at the start of the timeline."""
        self.timeline_view.scene.addEvent(
            FlightEventT0Marker(self.TRACK_HEIGHT))
