from qgis.PyQt.QtGui import (QPainter,
                             QWheelEvent,
                             QMouseEvent,
                             QColor
                             )
from qgis.PyQt.QtCore import (Qt,
                              pyqtSignal,
                              QRectF
                              )
from qgis.PyQt.QtWidgets import (QGraphicsView,
                                 QGraphicsScene
                                 )
from qgis.PyQt.QtSvg import QGraphicsSvgItem
from qgis.core import (Qgis,
                       QgsVectorLayer
                       )
from qgis.gui import QgsDockWidget
from FlightPath import FlightPath, FlightEvent
from FlightPath.FlightPathHandler import FlightPathHandler
from FlightPath.Track import Track
from FlightPath.Widgets.FlightEventBlock import FlightEventBlock, FlightEventPopupBlock


class TimelineScene(QGraphicsScene):
    """A QGraphicsScene that draws a grid and handles events."""

    def __init__(self, initial_grid_size=10):
        """Initialize the scene with a grid.

        Args:
            initial_grid_size (int, optional): Initial grid size in seconds. Defaults to 10.
        """
        super().__init__()
        self.grid_size = initial_grid_size  # Base grid size (initial value)
        self.grid_height = initial_grid_size  # Initial height of the grid

        self.events = []

    def drawBackground(self, painter: QPainter, rect: QRectF):
        """Draw a grid in the background of the scene."""
        painter.setPen(QColor(200, 200, 200, 125)
                       )  # Light gray color for grid lines

        # Draw vertical grid lines
        left = int(rect.left()) - (int(rect.left()) % self.grid_size)
        right = int(rect.right())
        for x in range(left, right, self.grid_size):
            painter.drawLine(x, int(rect.top()), x, int(rect.bottom()))

        # Draw horizontal grid lines
        top = int(rect.top()) - (int(rect.top()) % self.grid_height)
        bottom = int(rect.bottom())
        for y in range(top, bottom, self.grid_height):
            painter.drawLine(int(rect.left()), y, int(rect.right()), y)

    def setGridSize(self, grid_size: int):
        """Update the grid size based on zoom level.
        Args:
            grid_size (int): The new grid size.
        """
        self.grid_size = grid_size
        self.update()  # Redraw the scene to reflect the new grid size

    def addEvent(self, event: FlightEventBlock):
        """Add an event to the scene."""
        self.events.append(event)
        self.addItem(event)

    def removeEvent(self, event: FlightEventBlock):
        """Remove an event from the scene."""
        self.events.remove(event)
        self.removeItem(event)


class TimelineView(QGraphicsView):
    """TimelineView class for displaying the timeline."""

    ZOOM_STEP_SIZE = 1.1  # Scale factor for zoom in/out
    MAX_ZOOM = 75.0
    MIN_ZOOM = 1.0
    GRID_SIZE = 30
    eventSelectionChanged = pyqtSignal(object)
    eventAddEventBefore = pyqtSignal(FlightEvent)
    eventAddEventAfter = pyqtSignal(FlightEvent)

    def __init__(self):
        """Initialize the TimelineView."""
        super().__init__()
        self.scene = TimelineScene(self.GRID_SIZE)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.Antialiasing)

        # Enable horizontal scroll only
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        # Pan and zoom factors
        self.zoom_factor = self.MIN_ZOOM

    def clear(self):
        """Clear the timeline view."""
        for item in self.scene.items():
            self.scene.removeItem(item)
            del item
        self.scene.events.clear()
        self.scene.clear()
        self.scene.update()

    def wheelEvent(self, event: QWheelEvent):
        """Handle wheelEvent.

        Inherited from QGraphicsView
        """
        # Determine zoom direction and calculate new zoom factor
        scroll_is_positive = event.angleDelta().y() > 0
        ctrl_pressed = event.modifiers() & Qt.ControlModifier

        def zoom_out_of_bounds(zoom_factor: float) -> bool:
            return zoom_factor < self.MIN_ZOOM or zoom_factor > self.MAX_ZOOM

        if ctrl_pressed:
            zoom_change = self.ZOOM_STEP_SIZE if scroll_is_positive else 1 / self.ZOOM_STEP_SIZE
            new_zoom_factor = self.zoom_factor * zoom_change

            # Ensure zoom factor stays within bounds
            if zoom_out_of_bounds(new_zoom_factor):
                return
            self.zoom_factor = new_zoom_factor

            self.scene.setGridSize(int(self.scene.grid_size * zoom_change))
            self.auto_scale()

        else:
            currentPosition = self.horizontalScrollBar().value()
            self.horizontalScrollBar().setValue(
                currentPosition - self.GRID_SIZE if scroll_is_positive else currentPosition + self.GRID_SIZE)

    def refresh_grid(self):
        """Update the grid size based on the current zoom level."""
        if not self.scene.events:
            return
        viewport_width = self.viewport().width()
        total_duration = sum([e.event.duration() for e in self.scene.events])
        # Calculate width per time unit
        width_per_unit = viewport_width / total_duration
        self.scene.setGridSize(int(width_per_unit * self.GRID_SIZE))

    def auto_scale(self):
        """Automatically scale view to fit all clips in the visible area."""
        if not self.scene.events:
            return
        # Resize each event widget
        width_per_unit = self.scene.grid_size / self.GRID_SIZE
        for event_widget in self.scene.events:
            start_x = event_widget.event.start_time * width_per_unit
            width = event_widget.event.duration() * width_per_unit
            event_widget.setRect(
                start_x, 0, width, event_widget.rect().height())
        self.scene.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        """
        Handles click events for timeline view.

        Checks what type of object has been clicked and sends corresponding signal.
        """
        item = self.itemAt(event.pos())
        if item and isinstance(item, FlightEventPopupBlock | QGraphicsSvgItem):
            # Use temp variable to ensure this_item is always of type FlightEventPopupBlock
            this_item = item
            if isinstance(item, QGraphicsSvgItem):
                this_item = item.parentItem()

            if this_item.popup_side == FlightEventPopupBlock.PopupSide.LEFT:
                self.eventAddEventBefore.emit(this_item.parentItem().event)
            if this_item.popup_side == FlightEventPopupBlock.PopupSide.RIGHT:
                self.eventAddEventAfter.emit(this_item.parentItem().event)

        elif item and isinstance(item, FlightEventBlock):
            item.toggle_selected()
            if item.selected:
                self.eventSelectionChanged.emit(item.event)
            else:
                self.eventSelectionChanged.emit(None)
        else:
            for flight_event in self.scene.events:
                flight_event.selected = False
                flight_event.update_color()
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
        self.__flight_manager__ = FlightPathHandler()
        self.__flight_manager__.flight_path_changed.connect(self.path_changed)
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
        self.timeline_view.auto_scale()

    def __eventSelectionChanged(self, event: FlightEvent | None):
        """
        Handle the selection of a flight event.
        """
        self.current_event = event
        self.eventSelectionChanged.emit(event)

    def currentId(self) -> str:
        """
        Get the current flight path ID.

        Returns:
            str: The current flight path ID.
        """
        return self.__flight_manager__.currentId

    def path(self) -> FlightPath:
        """Return the current flight path."""
        return self.__flight_manager__.path()

    def set_current_id(self, layer_id: str):
        """
        Set the current flight path ID.

        Args:
            id (str): The ID of the flight path to set as the current.
        """
        self.__flight_manager__.set_current_id(layer_id)
        self.current_event = None

    def refresh(self, name: str):
        """
        Refresh the flight events table and update the display.

        Args:
            name (str): The name of the flight path.
        """
        self.setWindowTitle(f"Flight Events [{name}]")
        if self.__flight_manager__.currentId in self.__flight_manager__:
            self.__refresh_table()
        else:
            self.timeline_view.clear()

    def __refresh_table(self):
        """Refresh the flight events table and update the display."""
        self.timeline_view.clear()
        for event in self.__flight_manager__:
            self.add_event_rectangle(event)
        self.timeline_view.auto_scale()

    def add_path(self, path: FlightPath):
        """Add a new flight path to the table and update the display."""
        self.__flight_manager__.add_path(path)

    def modify_path(self, path: FlightPath):
        """Modify the current path."""
        self.__flight_manager__.modify_path(path)

    def add_event(self, event: FlightEvent):
        """Add a new event to the table and update the display.

        Args:
            event (FlightEvent): The event to add
        """
        try:
            self.__flight_manager__.add_event(event)
        except (AssertionError, ValueError) as e:
            self.log_message.emit(Qgis.MessageLevel.Critical, str(e))
            return

    def remove_event(self, event: FlightEvent | None):
        """Remove an event from the table and update the display.
        Args:
            event (FlightEvent | None): The event to remove
        Note:
            If event is None, no events will be removed.
        """
        if not event:
            return

        self.__flight_manager__.remove_event(event)

    def modify_event(self, new: FlightEvent):
        """Modify an event in the timeline"""
        assert self.current_event is not None
        self.__flight_manager__.modify_event(self.current_event, new)

    def add_event_rectangle(self, event: FlightEvent, const: bool = False):
        """
        Add a rectangle to the table representing a FlightEvent.

        Parameters:
        row (int): The row index to insert the event rectangle.
        event (FlightEvent): The FlightEvent to represent in the table.
        const (bool, optional): Whether the event is constant. Defaults to False.
        """
        duration_ratio = event.duration()/self.__flight_manager__.path().duration()
        event_widget = FlightEventBlock(
            self.TRACK_HEIGHT, duration_ratio, event, const)
        self.timeline_view.scene.addEvent(event_widget)

    def render(self, layer: QgsVectorLayer):
        """Render the flight path on the specified layer.

        Args:
            layer (QgsVectorLayer): The layer to render the flight path on.
        """
        if not layer.isValid():
            return

        layer_id = layer.id()
        if layer_id not in self.__flight_manager__:
            return

        track = Track(self.__flight_manager__.path(layer_id))
        track.render(layer)
