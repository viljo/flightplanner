from qgis.PyQt.QtGui import (QColor, QPainter, QDoubleValidator, QIntValidator,
                             QWheelEvent, QMouseEvent, QFontMetrics)
from qgis.PyQt.QtCore import (Qt, pyqtSignal, QObject, QRectF)
from qgis.PyQt.QtWidgets import (QWidget, QGraphicsView,
                                 QHBoxLayout, QRadioButton,
                                 QGraphicsScene, QGraphicsRectItem,
                                 QVBoxLayout, QPushButton, QFormLayout,
                                 QLineEdit, QCheckBox, QDockWidget,
                                 QButtonGroup,QSpinBox, QLabel)
from qgis.core import (QgsVectorLayer, QgsPoint, QgsPointXY, QgsLineString,
                       QgsGeometry, QgsFeature)
from qgis.gui import Qgis, QgsDockWidget
import numpy as np
from FlightPath import FlightPath, FlightEvent


class FlightPathHandler(QObject):
    """
    A class that handles the creation and management of FlightPath objects.

    The FlightPathHandler class provides methods for creating and managing FlightPath objects,
    which represent a series of points connected by lines. It also provides methods for
    adding and removing points from the FlightPath, as well as for saving and loading the
    FlightPath to and from a file.

    The FlightPathHandler class also provides a signal, `flight_event_saved`, which is emitted
    when a FlightPath is saved. This signal can be used by the main application to handle the
    saved FlightPath.
    """

    flight_event_saved = pyqtSignal(FlightEvent)
    flight_path_changed = pyqtSignal(FlightPath)
    time_range_changed = pyqtSignal(int)

    def __init__(self, parent: QObject = None):
        """Initialize the FlightPathHandler."""
        super().__init__(parent)
        self.flight_paths: dict[str, list[FlightPath]] = {}
        self.currentId: str = ""

    def add_path(self, path: FlightPath):
        """Add FlightPath to the current layer."""
        if self.currentId in self.flight_paths:
            self.flight_paths[self.currentId].append(path)
        else:
            self.flight_paths[self.currentId] = [path]

        self.flight_path_changed.emit(path)

    def add_event(self, event: FlightEvent):
        """Add a new event to the current FlightPath.

        Args:
            event (FlightEvent): The event to add.
        """
        if self.currentId in self.flight_paths:
            self.flight_paths[self.currentId][0].add_event(event)
        else:
            self.flight_paths[self.currentId] = []


    def set_current_id(self, layer_id: str) -> bool:
        """Set the current FlightPath to the one with the given layer_id.

        Args:
            layer_id (str): The layer_id of the FlightPath to set as the current one.
        Returns:
            bool: True if the current FlightPath was successfully set,
            False otherwise.
        Emits:
            `flight_path_changed` if `layer_id` is an existing path layer_id
        """
        if len(layer_id) == 0:
            return False

        if layer_id == self.currentId:
            return False

        self.currentId = layer_id

        if layer_id in self.flight_paths:
            self.flight_path_changed.emit(self.flight_paths[layer_id][0])

        return True

    def __getitem__(self, layer_id) -> list[FlightPath]:
        """Return a FlightPath based on `layer_id`."""
        return self.flight_paths[layer_id]

    def __iter__(self):
        """Return an iterator for the current layer id."""
        return iter(self.flight_paths[self.currentId])

    def __len__(self) -> int:
        """Return the ammount of FlightEvents connected to the current layer id."""
        return len(self.flight_paths[self.currentId])

    def __contains__(self, layer_id: str) -> bool:
        """Verify that the `id` id one of the cached layer ids."""
        return layer_id in self.flight_paths

    def path(self, layer_id: str | None = None) -> FlightPath:
        """
        Get the FlightPath object associated with the given layer_id.

        If no layer_id is provided, the current FlightPath is returned.
        Args:
            layer_id (str, optional): The layer_id of the FlightPath to get. Defaults to None.
        Returns:
            FlightPath: The FlightPath object associated with the given layer_id.
        """
        if layer_id is None:
            layer_id = self.currentId
        return self.flight_paths[layer_id][0]


class Track():
    """
    A class representing a track in a flight path.

    It provides methods for adding points to the track,
    calculating the length of the track, and converting
    the track to a QgsLineString object.
    """

    def __init__(self, path: FlightPath):
        """
        Initialize a new Track object.

        :param path: The FlightPath object to create the track from.
        """
        self.main_line = path.as_linestring()
        self.addons = QgsGeometry()
        self.time_markers = QgsGeometry()
        length = self.main_line.length()
        if path.get_active_path():
            total_duration = path.duration()
            self.__apply_addons__(total_duration, length, path.get_active_path())
            self.__add_time_markers__(total_duration, length, path.get_active_path()[0].addon.value)
        # self.__add_labels(event)

    def as_geometry(self) -> QgsGeometry:
        """Return the track as a QgsGeometry object."""
        return QgsGeometry.collectGeometry([QgsGeometry.fromPolyline(self.main_line.points()), self.addons, self.time_markers])

    def __add_labels__(self, event: FlightEvent):
        """
        Add labels to the track.

        Args:
            event (FlightEvent): The FlightEvent to add labels for.
        """
        duration = event.duration()
        length = self.main_line.length()
        points = [self.main_line.interpolate(length * (d/duration)).asPoint() for d in range(1, duration + 1)]
        for i, point in enumerate(points):
            text = f"-{i}"
            label_geometry = QgsGeometry.fromPointXY(QgsPointXY(point.x(), point.y()))
            label_geometry.addText(text)
            # Add label to the track geometry
            self.main_line.addGeometry(label_geometry)

    def __apply_addons__(self, total_duration:int, total_length: float, events: list[FlightEvent]):
        """
        Apply addons to the track.

        Args:
            total_duration (int): The total duration of the track.
            total_length (float): The total length of the track.
            events (list[FlightEvent]): The list of FlightEvent objects representing the events on the track.
        """
        addons = []
        for event in events:
            # Calculate exact proportions based on time segments
            if not event.isActive:
                continue
            # Calculate proportions based on time segments
            start_proportion = event.start_time / total_duration
            end_proportion = event.end_time / total_duration

            # Convert proportions to distances along geometry
            start_distance = total_length * start_proportion
            end_distance = total_length * end_proportion
            substring = QgsGeometry.fromPolyline(self.main_line.curveSubstring(start_distance, end_distance))
            addons.append(event.addon.apply(substring))
        self.addons = QgsGeometry.collectGeometry(addons)

    def __add_time_markers__(self, duration: int, length: float, width: float):
        """
        Add a time markers to the track.

        Args:
            duration (int): The duration of the track.
            length (float): The length of the track.
            width (float): The width of the track.
        """
        points = [self.main_line.interpolatePoint(length * (d/duration)) for d in range(1, duration + 1)]
        for i in range(0, len(points)-1):
            # Get direction vector between current and next point
            d = width
            if i > 10:
                if i % 30 != 0:
                    continue
                d = width * 4

            current_point = points[i]
            next_point = points[i+1]
            assert current_point and next_point
            dx = next_point.x() - current_point.x()
            dy = next_point.y() - current_point.y()

            # Calculate perpendicular vector
            perp_x = -dy
            perp_y = dx

            # Normalize and scale
            length = (perp_x**2 + perp_y**2)**0.5
            perp_x = (perp_x/length) * d
            perp_y = (perp_y/length) * d

            # Create perpendicular marker line
            marker_line = QgsLineString([
                QgsPoint(current_point.x() - perp_x, current_point.y() - perp_y),
                QgsPoint(current_point.x() + perp_x, current_point.y() + perp_y)
            ])
            # Add marker line to the track
            self.time_markers.addPart(marker_line, Qgis.GeometryType.Line)


class FlightEventDockWidget(QgsDockWidget):
    """
    A dockable widget that provides an editor for creating and modifying FlightEvent objects.

    The FlightEventDockWidget allows the user to view and edit the properties of a FlightEvent,
    including its start time, end time, duration, velocity, heading, direction, and banking angle.
    The widget provides input fields, radio buttons, and a checkbox for setting these properties,
    as well as buttons for saving the changes or canceling the edit.

    The widget emits two signals when the FlightEvent is saved or modified: `event_saved` and `event_modified`,
    which can be used by the main application to handle the changes.
    """

    event_saved = pyqtSignal(FlightEvent)
    event_modified = pyqtSignal(FlightEvent)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)

    def __init__(self, parent=None):
        """
        Initialize the FlightEventDockWidget.

        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__("Flight Event Editor", parent)

        # Main widget in the docked panel
        self.main_widget = QWidget(self)
        self.setWidget(self.main_widget)

        # Layouts and fields
        layout = QVBoxLayout(self.main_widget)

        form_layout = QFormLayout()

        # Fields for FlightEvent properties
        self.start_time_input = QLineEdit()
        self.end_time_input = QLineEdit()
        self.active_checkbox = QCheckBox("Active")
        self.event_radio_group = QButtonGroup()
        self.left_turn = QRadioButton("Left")
        self.right_turn = QRadioButton("Right")
        self.no_turn = QRadioButton("No turn")
        self.event_radio_group.addButton(self.left_turn)
        self.event_radio_group.addButton(self.right_turn)
        self.event_radio_group.addButton(self.no_turn)
        self.radio_button_layout = QHBoxLayout()
        self.radio_button_layout.addWidget(self.left_turn)
        self.radio_button_layout.addWidget(self.no_turn)
        self.radio_button_layout.addWidget(self.right_turn)
        self.event_radio_group.setId(self.left_turn, FlightEvent.Direction.LEFT)
        self.event_radio_group.setId(self.right_turn, FlightEvent.Direction.RIGHT)
        self.event_radio_group.setId(self.no_turn, FlightEvent.Direction.NONE)
        self.event_radio_group.button(FlightEvent.Direction.NONE).setChecked(True)

        self.corridor = QRadioButton("Corridor")
        self.sun_feather = QRadioButton("Sun feather")
        self.sun_feather.setEnabled(False)
        self.no_addon = QRadioButton("No addon")
        self.addon_radio_layout = QHBoxLayout()
        self.addon_radio_layout.addWidget(self.no_addon)
        self.addon_radio_layout.addWidget(self.corridor)
        self.addon_radio_layout.addWidget(self.sun_feather)

        self.addon_radio_group = QButtonGroup()
        self.addon_radio_group.addButton(self.corridor)
        self.addon_radio_group.addButton(self.no_addon)
        self.addon_radio_group.addButton(self.sun_feather)
        self.addon_radio_group.setId(self.corridor, FlightEvent.AddOn.Option.CORRIDOR)
        self.addon_radio_group.setId(self.sun_feather, FlightEvent.AddOn.Option.SUN_FEATHER)
        self.addon_radio_group.setId(self.no_addon, FlightEvent.AddOn.Option.NONE)
        self.addon_radio_group.button(FlightEvent.AddOn.Option.NONE).setChecked(True)

        self.addon_option_width = QLineEdit()
        self.addon_option_width.setMaxLength(5)
        self.addon_option_width.setValidator(QIntValidator(100, 10000))
        self.addon_option_width.setPlaceholderText("100")

        self.addon_option_count = QSpinBox()
        self.addon_option_count.setRange(1, 4)
        self.addon_option_count.setValue(0)
        self.addon_option_count.setSingleStep(1)
        self.addon_option_count.setWrapping(True)
        self.addon_option_count.setAlignment(Qt.AlignCenter)

        self.addon_option_layout = QHBoxLayout()
        option_width_label = QLabel("Width:")
        option_count_label = QLabel("Count:")
        self.addon_option_layout.addWidget(option_width_label)
        self.addon_option_layout.addWidget(self.addon_option_width)
        self.addon_option_layout.addWidget(option_count_label)
        self.addon_option_layout.addWidget(self.addon_option_count)

        self.start_time_input.setMaxLength(10)
        self.start_time_input.setValidator(QIntValidator(-1000,1000))

        self.end_time_input.setMaxLength(10)
        self.end_time_input.setValidator(QIntValidator(-1000,1000))

        self.banking_angle = QLineEdit()
        self.banking_angle.setMaxLength(3)
        self.banking_angle.setValidator(QDoubleValidator(0, 60, 2))
        self.banking_angle.setPlaceholderText("0.0")

        form_layout.addRow("Start Time:", self.start_time_input)
        form_layout.addRow("End Time:", self.end_time_input)
        form_layout.addRow("Direction:", self.radio_button_layout)
        form_layout.addRow("Banking Angle [deg]:", self.banking_angle)
        form_layout.addRow("Addon:", self.addon_radio_layout)
        form_layout.addRow("Addon options:", self.addon_option_layout)
        form_layout.addRow("Active:", self.active_checkbox)

        layout.addLayout(form_layout)
        # Buttons for saving changes
        save_cancel_layout = QHBoxLayout()
        self.save_button = QPushButton("Create Flight Event")
        self.cancel_button = QPushButton("Cancel")
        save_cancel_layout.addWidget(self.save_button)
        save_cancel_layout.addWidget(self.cancel_button)
        layout.addLayout(save_cancel_layout)

        # Initialize event placeholder
        self.current_event = None  # Holds the current event being edited

        # Connect signals for save and cancel
        self.save_button.clicked.connect(self.save_event)
        self.cancel_button.clicked.connect(self.load_event)

        self.active_checkbox.stateChanged.connect(self.toggle_event_active)

        self.event_radio_group.buttonClicked.connect(self.__update_direction)
        self.addon_radio_group.buttonClicked.connect(self.__update_addon)

        self.__clear__()
        self.__update_direction(self.no_turn)
        self.__update_addon(self.no_addon)

    def __update_addon(self, button):
        """Callback for addon radio group clicks."""
        addon_selected = self.addon_radio_group.id(button) != FlightEvent.AddOn.Option.NONE
        self.addon_option_count.setEnabled(addon_selected)
        self.addon_option_width.setEnabled(addon_selected)
        if not addon_selected:
            self.addon_option_width.setText("100")
            self.addon_option_count.setValue(0)

    def __update_direction(self, button):
        """Handle button group clicks."""
        turnChecked = self.event_radio_group.id(button) != FlightEvent.Direction.NONE
        self.banking_angle.setEnabled(turnChecked)
        if not turnChecked:
            self.banking_angle.setText("0.0")

    def toggle_event_active(self):
        """Toggle the active state of the current event."""
        if self.current_event:
            self.current_event.isActive = self.active_checkbox.isChecked()
            self.event_modified.emit(self.current_event)

    def load_event(self, event: FlightEvent | None = None):
        """Load an existing event into the form for editing, or clear for new event."""
        self.current_event = event
        if event:
            self.start_time_input.setText(str(event.start_time))
            self.end_time_input.setText(str(event.end_time))
            self.active_checkbox.setChecked(event.isActive)
            self.active_checkbox.setEnabled(True)

            self.event_radio_group.button(event.direction).setChecked(True)
            self.addon_radio_group.button(event.addon.option).setChecked(True)
            if event.addon.option != FlightEvent.AddOn.Option.NONE:
                self.addon_option_width.setText(str(event.addon.value))
                self.addon_option_count.setValue(event.addon.count)
            if event.direction != FlightEvent.Direction.NONE:
                self.banking_angle.setText(f"{np.degrees(event.theta):1.2f}")
                self.banking_angle.setEnabled(True)
            else:
                self.banking_angle.setText("0.0")
                self.banking_angle.setEnabled(False)

            self.save_button.setText("Update Flight Event")
        else:
            self.__clear__()

    def refresh(self):
        """Refresh the form to its initial state."""
        self.__clear__()
        self.current_event = None

    def __clear__(self):
        self.start_time_input.setText("0")
        self.end_time_input.setText("0")
        self.active_checkbox.setChecked(True)
        self.active_checkbox.setEnabled(False)
        self.event_radio_group.button(FlightEvent.Direction.NONE).setChecked(True)
        self.addon_radio_group.button(FlightEvent.AddOn.Option.NONE).setChecked(True)
        self.addon_option_width.setText("100")
        self.addon_option_width.setEnabled(False)
        self.addon_option_count.setValue(0)
        self.addon_option_count.setEnabled(False)
        self.banking_angle.setText("0")
        self.banking_angle.setEnabled(False)
        self.save_button.setText("Create Flight Event")

    def save_event(self):
        """Save the current form data back to the event or create a new one."""
        start_time = int(self.start_time_input.text())
        end_time = int(self.end_time_input.text())
        direction = FlightEvent.Direction(self.event_radio_group.checkedId())
        banking_angle = float(self.banking_angle.text().replace(",", "."))
        addon_count = int(self.addon_option_count.text())
        addon_width = float(self.addon_option_width.text())
        addon_type = FlightEvent.AddOn.Option(self.addon_radio_group.checkedId())
        addon = FlightEvent.AddOn(addon_type, addon_width, addon_count)
        try:
            new_event = FlightEvent(start_time, end_time, 1, direction, addon, banking_angle)
        except (AssertionError, ValueError) as e:
            self.event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return
        if self.current_event:
            # Update existing event
            self.current_event = new_event
            self.event_modified.emit(self.current_event)
            self.load_event(None)  # Clear the form
        else:
            # Create a new FlightEvent
            self.event_saved.emit(new_event)
            self.__clear__()


class TimelineScene(QGraphicsScene):
    """A QGraphicsScene that draws a grid and handles events."""

    def __init__(self, initial_grid_size=10):
        """Initialize the scene with a grid.

        Args:
            initial_grid_size (int, optional): Initial grid size in seconds. Defaults to 10.
        """
        super().__init__()
        self.grid_size = initial_grid_size  # Base grid size (initial value)

        self.events = []

    def drawBackground(self, painter: QPainter, rect: QRectF):
        """Draw a grid in the background of the scene."""
        painter.setPen(QColor(200, 200, 200, 125))  # Light gray color for grid lines

        # Draw vertical grid lines
        left = int(rect.left()) - (int(rect.left()) % self.grid_size)
        right = int(rect.right())
        for x in range(left, right, self.grid_size):
            painter.drawLine(x, int(rect.top()), x, int(rect.bottom()))

        # Draw horizontal grid lines
        row_height = int(self.events[0].rect().height()) if self.events else 20
        top = int(rect.top()) - (int(rect.top()) % row_height)
        bottom = int(rect.bottom())
        for y in range(top, bottom, row_height):
            painter.drawLine(int(rect.left()), y, int(rect.right()), y)

    def setGridSize(self, grid_size: int):
        """Update the grid size based on zoom level.
        Args:
            grid_size (int): The new grid size.
        """
        self.grid_size = grid_size
        self.update()  # Redraw the scene to reflect the new grid size

    def addEvent(self, event: 'FlightEventWidget'):
        """Add an event to the scene."""
        self.events.append(event)
        self.addItem(event)


class TimelineView(QGraphicsView):
    """TimelineView class for displaying the timeline."""

    ZOOM_STEP_SIZE = 1.1  # Scale factor for zoom in/out
    MAX_ZOOM = 75.0
    MIN_ZOOM = 1.0
    GRID_SIZE = 30
    eventSelectionChanged = pyqtSignal(object)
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

        def zoom_out_of_bounds() -> bool:
            return self.zoom_factor < self.MIN_ZOOM or self.zoom_factor > self.MAX_ZOOM

        if ctrl_pressed:
            zoom_change = self.ZOOM_STEP_SIZE if scroll_is_positive else 1 / self.ZOOM_STEP_SIZE
            new_zoom_factor = self.zoom_factor * zoom_change

            # Ensure zoom factor stays within bounds
            if zoom_out_of_bounds():
                return
            self.zoom_factor = new_zoom_factor

            self.scene.setGridSize(int(self.scene.grid_size * zoom_change))
            self.auto_scale()

        else:
            currentPosition = self.horizontalScrollBar().value()
            self.horizontalScrollBar().setValue(currentPosition - 30 if scroll_is_positive else currentPosition + 30)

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
            event_widget.setRect(start_x, 0, width, event_widget.rect().height())
        self.scene.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        """Snap item to grid on mouse release if item is movable."""
        item = self.itemAt(event.pos())
        if item and isinstance(item, FlightEventWidget):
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

class FlightChartWidget(QgsDockWidget):
    """
    The `FlightChartWidget` displays a table of flight events.

    It provides the following functionality:
    - Initializes the UI with a table to display flight even
    - Adds new flight events to the table and updates the display.
    - Adds a rectangle to the table representing a `FlightEvent`, connecting signals for hover and click actions.
    - Refreshes the display when a flight event is modified.
    - Renders the flight path on a specified layer.
    """
    TRACK_HEIGHT = 30
    event_hovered = pyqtSignal(object)  # Signal for main window to handle hover
    eventSelectionChanged = pyqtSignal(object)
    event_created = pyqtSignal(int) # emit start time of a new event
    path_changed = pyqtSignal(FlightPath)
    time_range_changed = pyqtSignal(int)
    log_message = pyqtSignal(Qgis.MessageLevel, str)

    def __init__(self, parent=None):
        """
        Initialize the FlightChartWidget.

        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__("Flight Events", parent)

        # Main widget in the docked panel
        self.timeline_view = TimelineView()
        self.setWidget(self.timeline_view)
        self.__flight_manager__ = FlightPathHandler()
        self.__flight_manager__.flight_path_changed.connect(self.path_changed)
        self.timeline_view.eventSelectionChanged.connect(self.eventSelectionChanged)
        self.current_event = None

    def resizeEvent(self, event):
        """Handle resize events.

        Inherited from QgsDockWidget.
        """
        super().resizeEvent(event)
        self.timeline_view.auto_scale()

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

    def __refresh_table(self):
        """Refresh the flight events table and update the display."""
        self.timeline_view.clear()
        for flight_path in self.__flight_manager__:
            for event in flight_path:
                self.add_event_rectangle(event)
        self.timeline_view.auto_scale()

    def add_path(self, path: FlightPath):
        """Add a new flight path to the table and update the display."""
        self.__flight_manager__.add_path(path)

    def add_event(self, event: FlightEvent):
        """Add a new event to the table and update the display.

        Args:
            event (FlightEvent): The event to add
        """
        try:
            self.__flight_manager__.add_event(event)
        except (AssertionError, ValueError) as e:
            self.log_message.emit(Qgis.MessageLevel.Warning, str(e))

    def add_event_rectangle(self, event: FlightEvent, const: bool = False):
        """
        Add a rectangle to the table representing a FlightEvent.

        Parameters:
        row (int): The row index to insert the event rectangle.
        event (FlightEvent): The FlightEvent to represent in the table.
        const (bool, optional): Whether the event is constant. Defaults to False.
        """
        duration_ratio = event.duration()/self.__flight_manager__.path().duration()
        event_widget = FlightEventWidget(self.TRACK_HEIGHT, duration_ratio, event, const)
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

        provider = layer.dataProvider()
        assert provider is not None, "Layer has no data provider"
        provider.truncate()

        track = Track(self.__flight_manager__.path(layer_id))
        feature = QgsFeature()
        feature.setGeometry(track.as_geometry())
        provider.addFeatures([feature])
        layer.updateExtents()
        layer.triggerRepaint()


class FlightEventWidget(QGraphicsRectItem):
    """A FlightEventWidget representing a FlightEvent in a table."""

    def __init__(self, height: int, size_ratio: float, event: FlightEvent, const: bool = True):
        """
        Initialize the FlightEventWidget.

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
        angleStr = f"Angle: {np.degrees(self.event.theta):.2f}," if self.event.theta else ""
        self.tooltip = f"Start: {self.event.start_time}, End: {self.event.end_time}, Direction: {self.event.direction},{angleStr} Addon: {self.event.addon.option}"
        self.setToolTip(self.tooltip)

    def toggle_selected(self):
        """Toggle the selected state of the event."""
        self.selected = not self.selected
        self.update_color()

    def update_color(self):
        """Update the color of the event based on its selected state."""
        self.active_color = QColor(100, 150, 255) if self.event.isActive else QColor(200, 200, 200)
        self.setBrush(self.active_color.darker(120) if self.selected else self.active_color)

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


class FirstPathWidget(QDockWidget):
    """A widget for adding the first flight path to the flight manager."""

    path_changed = pyqtSignal(FlightPath)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)

    def __init__(self, point: QgsPoint, parent=None):
        """
        Initialize the FirstPathWidget.

        Args:
            point (QgsPoint): The starting point of the flight path.
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self.setWindowTitle("Add First Track")
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setFeatures(QDockWidget.DockWidgetMovable)
        self.main_widget = QWidget()
        self.setWidget(self.main_widget)
        self.top_layout = QVBoxLayout()
        layout = QFormLayout()
        self.main_widget.setLayout(self.top_layout)

        self.x_input = QLineEdit()
        self.x_input.setText(f"{point.x():5.5f}")
        self.x_input.setValidator(QDoubleValidator(0, 10000, 5))

        self.y_input = QLineEdit()
        self.y_input.setText(f"{point.y():5.5f}")
        self.y_input.setValidator(QDoubleValidator(0, 10000, 5))

        self.z_input = QLineEdit()
        if point.is3D():
            self.z_input.setText(f"{point.z():5.5f}")
        else:
            self.z_input.setText("0,0")
        self.z_input.setValidator(QDoubleValidator(0, 10000, 5))

        self.velocity_input = QLineEdit()
        self.velocity_input.setText("100")
        self.velocity_input.setValidator(QIntValidator(0, 1000))

        layout.addRow("Velocity [m/s]:", self.velocity_input)

        self.duration_input = QLineEdit()
        self.duration_input.setText("100")
        self.duration_input.setValidator(QIntValidator(1, 1000))

        self.heading = QLineEdit()
        self.heading.setText("0")
        self.heading.setValidator(QIntValidator(0, 360))
        layout.addRow("Heading [deg]:", self.heading)

        layout.addRow("X", self.x_input)
        layout.addRow("Y", self.y_input)
        layout.addRow("Z", self.z_input)

        layout.addRow("Duration [s]:", self.duration_input)

        self.dt_input = QLineEdit()
        self.dt_input.setText("0,1")
        self.dt_input.setValidator(QDoubleValidator(0, 1, 5))
        layout.addRow("dt [s]:", self.dt_input)

        button_layout = QHBoxLayout()
        button_layout.setAlignment(Qt.AlignRight)
        add_button = QPushButton("Add")
        add_button.clicked.connect(self.__add_path)
        button_layout.addWidget(add_button)
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.__cancel_path)
        button_layout.addWidget(cancel_button)

        self.top_layout.addLayout(layout)
        self.top_layout.addLayout(button_layout)

    def setPoint(self, point: QgsPoint):
        """Set the starting point of the flight path.

        Args:
            point (QgsPoint): The starting point of the flight path.
        """
        self.x_input.setText(f"{point.x():5.5f}")
        self.y_input.setText(f"{point.y():5.5f}")
        if point.is3D():
            self.z_input.setText(f"{point.z():5.5f}")
        else:
            self.z_input.setText("0.00")

    def __add_path(self):
        """Add the flight path to the flight manager."""
        self.hide()
        velocity = int(self.velocity_input.text())
        x = float(self.x_input.text().replace(",", "."))
        y = float(self.y_input.text().replace(",", "."))
        z = float(self.z_input.text().replace(",", "."))
        heading = np.radians(int(self.heading.text()))

        point = np.array([[x], [y], [z]])
        try:
            self.path_changed.emit(FlightPath(initial_position=point,
                                              initial_velocity=velocity,
                                              heading=heading,
                                              inclination=0
                                              )
                                   )
        except (AssertionError, ValueError) as e:
            self.event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return

    def __cancel_path(self):
        """Cancel adding the flight path."""
        self.hide()
