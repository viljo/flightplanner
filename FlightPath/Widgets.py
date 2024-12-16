from qgis.PyQt.QtGui import QColor, QPainter, QDoubleValidator, QIntValidator
from qgis.PyQt.QtCore import Qt, QRect, pyqtSignal, QObject
from qgis.PyQt.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QRadioButton, QHBoxLayout, QPushButton, QFormLayout, QLineEdit, QCheckBox, QDockWidget, QTableWidget, QHeaderView, QAbstractScrollArea, QButtonGroup, QSpinBox, QLabel
from qgis._core import QgsGeometryUtils
from qgis.core import QgsVectorLayer, QgsPoint, QgsPointXY, QgsLineString, QgsGeometry, QgsFeature
from qgis.core.additions import qgsgeometry
from qgis.gui import Qgis, QgsMapCanvas, QgsDockWidget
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

    def __init__(self, parent: QObject=None):
        super().__init__(parent)
        self.flight_paths: dict[str, list[FlightPath]] = {}
        self.currentId: str = ""
    
    def add_event(self, event: FlightEvent, point = np.ndarray([3,1])):
        if self.currentId in self.flight_paths:
            self.flight_paths[self.currentId][0].add_event(event)
        else:
            self.flight_paths[self.currentId] = []

        self.flight_paths[self.currentId].append(FlightPath(initial_position=point, start_time=event.start_time, end_time=event.end_time, heading=event.theta, flight_events=[event]))
        self.flight_path_changed.emit(self.flight_paths[self.currentId][0])

    def set_current_id(self, id: str) -> bool:
        """Set the current FlightPath to the one with the given id.
        Args:
            id (str): The id of the FlightPath to set as the current one.

        Returns:
            bool: True if the current FlightPath was successfully set, False otherwise.
        Emits:
            `flight_path_changed` if `id` is an existing path id
        """
        if len(id) == 0:
            return False

        if id == self.currentId:
            return False
        
        self.currentId = id

        if id in self.flight_paths:
            self.flight_path_changed.emit(self.flight_paths[id][0])

        return True
        
    def __getitem__(self, id) -> list[FlightPath]:
        return self.flight_paths[id]
    
    def __iter__(self):
        return iter(self.flight_paths[self.currentId])

    def __len__(self) -> int:
        return len(self.flight_paths[self.currentId])
    
    def __contains__(self, id: str) -> bool:
        return id in self.flight_paths

    # def __delitem__(self, id):
    #     del self.flight_paths[self.currentId][id]
    
    def path(self, id: str | None = None) -> FlightPath:
        if id is None:
            id = self.currentId
        return self.flight_paths[id][0]


class Track():
    """
    A class representing a track in a flight path.

    This class extends the QgsGeometry class to represent a track in a flight path.
    It provides methods for adding points to the track, calculating the length of the track,
    and converting the track to a QgsLineString object.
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
        if path.flight_events:
            total_duration = sum([e.duration() for e in path.flight_events])
            self.__apply_addons__(total_duration, length, path.flight_events)
            self.__add_time_markers__(total_duration, length, path.flight_events[0].addon.value)
        # self.__add_labels(event)
    
    def as_geometry(self) -> QgsGeometry:
        return QgsGeometry.collectGeometry([QgsGeometry.fromPolyline(self.main_line.points()), self.addons, self.time_markers])

    def __add_labels__(self, event:FlightEvent):
        """
        Add labels to the track.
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
        """
        points = [self.main_line.interpolatePoint(length * (d/duration)) for d in range(1, duration + 1)]
        for i in range(0, len(points)-1):
            # Get direction vector between current and next point
            d = width
            if i > 10:
                if i % 30 != 0:
                    continue
                d = width * 4

            dx = points[i+1].x() - points[i].x()
            dy = points[i+1].y() - points[i].y()
            
            # Calculate perpendicular vector
            perp_x = -dy
            perp_y = dx
            
            # Normalize and scale
            length = (perp_x**2 + perp_y**2)**0.5
            perp_x = (perp_x/length) * d
            perp_y = (perp_y/length) * d
            
            # Create perpendicular marker line
            marker_line = QgsLineString([
                QgsPoint(points[i].x() - perp_x, points[i].y() - perp_y),
                QgsPoint(points[i].x() + perp_x, points[i].y() + perp_y)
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
        self.start_time_input.setValidator(QIntValidator(0,1000))

        self.end_time_input.setMaxLength(10)
        self.end_time_input.setValidator(QIntValidator(0,1000))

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
        addon_selected = self.addon_radio_group.id(button) != FlightEvent.AddOn.Option.NONE
        self.addon_option_count.setEnabled(addon_selected)
        self.addon_option_width.setEnabled(addon_selected)
        if not addon_selected:
            self.addon_option_width.setText("100")
            self.addon_option_count.setValue(0)
    
    def __update_direction(self, button):
        """Handle button group clicks."""
        turnChecked = (self.event_radio_group.id(button) != FlightEvent.Direction.NONE)
        self.banking_angle.setEnabled(turnChecked)
        if not turnChecked:
            self.banking_angle.setText("0.0")

    def toggle_event_active(self):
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
            new_event =  FlightEvent(start_time, end_time, 1, direction, addon, banking_angle)
        except AssertionError as e:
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

class FlightChartWidget(QgsDockWidget):
    """
    The `FlightChartWidget` class is a docked panel that displays a table of flight events. It provides the following functionality:
    
    - Initializes the UI with a table to display flight events, with one column per time unit and a row for each flight path, plus an extra row for a merged path.
    - Adds new flight events to the table and updates the display.
    - Handles cell click events to trigger the creation of a new event.
    - Adds a rectangle to the table representing a `FlightEvent`, connecting signals for hover and click actions.
    - Adds a merged path to the table display, which represents the combined events from all the flight paths.
    - Refreshes the display when a flight event is modified.
    - Renders the flight path on a specified layer.
    """
    event_hovered = pyqtSignal(object)  # Signal for main window to handle hover
    event_selected = pyqtSignal(FlightEvent)  # Signal for main window to handle click
    event_deselected = pyqtSignal(object)  # Signal for main window to handle click
    event_created = pyqtSignal(int) # emit start time of a new event
    path_changed = pyqtSignal(FlightPath)
    time_range_changed  = pyqtSignal(int)
    log_message = pyqtSignal(Qgis.MessageLevel, str)
    def __init__(self, canvas: QgsMapCanvas, parent=None):
        """
        This is the constructor for the `FlightChartWidget` class,
        which is a docked panel that displays a table of flight events.
        The constructor takes in a `time_range` parameter, which represents the total timeline range (e.g. start to end time in minutes),
        and an optional list of `FlightPath` objects, which represent the flight paths with their associated events.
        
        The constructor sets up the main widget and layout,
        creates a `QTableWidget` to display the flight events,
        and calls the `init_ui()` method to initialize the UI elements.
        The table is configured to have one column per time unit and a row for each flight path,
        plus an extra row for a merged path.

        Args:
            time_range (int): The total timeline range (e.g. start to end time in minutes).
            flight_paths (list[FlightPath], optional): A list of `FlightPath` objects, which represent the flight paths with their associated events. Defaults to an empty list.
        """
        super().__init__("Flight Events", parent)

        # Main widget in the docked panel
        self.main_widget = QWidget(self)
        self.setWidget(self.main_widget)
        self.main_layout = QHBoxLayout(self.main_widget)
        self.__flight_manager__ = FlightPathHandler()
        
        # if flight_paths:
        #     self.flight_paths[self.currentId] = flight_paths # List of FlightPaths with FlightEvents

        self.time_range_set = False
        self.table = QTableWidget()  # +1 for the merged path
        self.table.setRowCount(1)
        self.main_layout.addWidget(self.table)
        self.table.resizeColumnsToContents()
        self.init_ui()
        self.__flight_manager__.time_range_changed.connect(self.on_time_range_changed)
        self.__flight_manager__.flight_path_changed.connect(self.path_changed)

    def currentId(self) -> str:
        return self.__flight_manager__.currentId

    def path(self) -> FlightPath:
        return self.__flight_manager__.path()

    def set_current_id(self, id: str):
        self.__flight_manager__.set_current_id(id)
        self.current_event = None
    
    def on_time_range_changed(self, time_range):
        self.time_range_set = True
        self.__refresh_table(time_range)
    
    def refresh(self, name: str):
        self.setWindowTitle(f"Flight Events [{name}]")
        self.table.clearContents()
        self.table.setRowCount(0)
        self.table.setColumnCount(0)
        if self.__flight_manager__.currentId in self.__flight_manager__:
            self.__refresh_table(self.__flight_manager__.path().duration())

    def __refresh_table(self, time_range):
        self.table.clearContents()
        self.table.setRowCount(len(self.__flight_manager__))
        self.table.setColumnCount(time_range)
        for row, flight_path in enumerate(self.__flight_manager__):
            for event in flight_path.flight_events:
                self.add_event_rectangle(row, event)

    def init_ui(self):
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setVisible(False)

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)

        self.table.setColumnWidth(1,1)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.table.setShowGrid(False)
        self.table.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)

    def add_event(self, event: FlightEvent, point = np.ndarray([3,1])):
        """Add a new event to the table and update the display.

        Args:
            event (FlightEvent): The event to add
            point (np.ndarray([3,1])): Optional point where the event was added. Only used as the start point the first flight path
        """
        try:
            self.__flight_manager__.add_event(event, point)
        except AssertionError as e:
            self.log_message.emit(Qgis.MessageLevel.Warning, str(e))

    def add_event_rectangle(self, row: int, event: FlightEvent, const: bool = False):
        """
        Add a rectangle to the table representing a FlightEvent.

        Parameters:
        row (int): The row index to insert the event rectangle.
        event (FlightEvent): The FlightEvent to represent in the table.
        """
        # Calculate the position and span of the rectangle in columns
        start_col = event.start_time
        end_col = event.end_time
        span = end_col - start_col

        # Insert a custom FlightEventWidget in the cell range
        self.table.setSpan(row, start_col, 1, span)
        event_widget = FlightEventWidget(event, const)
        self.table.setCellWidget(row, start_col, event_widget)

        # Connect signals for hover and click actions
        event_widget.hovered.connect(self.event_hovered)
        event_widget.selected.connect(self.event_selected)
        event_widget.deselected.connect(self.event_deselected)
    
    def render(self, layer: QgsVectorLayer):
        """Render the flight path on the specified layer."""
        layer.dataProvider().truncate()

        track = Track(self.__flight_manager__.path())
        feature = QgsFeature()
        feature.setGeometry(track.as_geometry())
        layer.dataProvider().addFeatures([feature])
        layer.updateExtents()
        layer.triggerRepaint()

class FlightEventWidget(QWidget):
    """
    The `FlightEventWidget` class is a custom widget that represents a single flight event in a Gantt chart-style display. It provides the following functionality:
    
    - Displays the duration and direction of the flight event using a colored rectangle.
    - Allows the user to toggle the active state of the flight event by clicking on the widget.
    - Emits signals when the widget is hovered over (`hovered`) or clicked (`clicked`), passing the corresponding `FlightEvent` object.
    - Updates the color of the widget based on the active state of the flight event.
    """
    hovered = pyqtSignal(object)
    selected = pyqtSignal(FlightEvent)
    deselected = pyqtSignal(object)
    def __init__(self, event: FlightEvent, const: bool = True, parent=None):
        super().__init__(parent)
        self.event = event
        self.const = const
        self.setMinimumHeight(20)  # Adjust height based on visual requirements
        self.active_color = QColor(100, 150, 255) if event.isActive else QColor(200, 200, 200)
        self.update_color()
        self.highlighted = False
        # self.setMouseTracking(True)
        # Make widget clickable
        self.setAttribute(Qt.WA_StyledBackground, True)


    def mousePressEvent(self, event):
        """Emit clicked signal when the event widget is clicked."""
        self.highlighted = not self.highlighted
        self.update_color()
        self.update()  # Redraw the widget with the new color
        if self.highlighted:
            self.selected.emit(self.event)
        else:
            self.deselected.emit(None)
        # self.clicked.emit(self.highlighted self.event else None)

    def toggle_active_status(self, event):
        # Toggle the event's active state and update the color
        if self.const:
            return
        self.event.isActive = not self.event.isActive

        self.update_color()
        self.update()  # Redraw the widget with the new color

    def update_color(self):
        # Update color based on active state
        self.active_color = QColor(100, 150, 255) if self.event.isActive else QColor(200, 200, 200)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw rectangle to represent the FlightEvent duration
        rect = QRect(0, 0, self.width(), self.height())
        painter.setBrush(self.active_color)
        if self.highlighted:
             painter.setBrush(self.active_color.darker(120))
        painter.drawRoundedRect(rect, 2, 2)
        # Optional: add text label for event details (start time or duration)
        painter.setPen(Qt.black)
        angleStr = "Angle: %.2f," % np.degrees(self.event.theta) if self.event.theta else ""
        painter.drawText(rect, Qt.AlignVCenter, f"Begin: {self.event.start_time}, End: {self.event.end_time}, Direction: {self.event.direction}, {angleStr} Addon: {self.event.addon.option}")

class FirstPathWidget(QDockWidget):
    path_changed = pyqtSignal(FlightPath)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)
    def __init__(self, point: QgsPoint, parent=None):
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

        layout.addRow("Velocity [m/s]:",self.velocity_input)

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
        self.x_input.setText(f"{point.x():5.5f}")
        self.y_input.setText(f"{point.y():5.5f}")
        if point.is3D():
            self.z_input.setText(f"{point.z():5.5f}")
        else:
            self.z_input.setText("0.00")

    def __add_path(self):
        self.hide()
        end_time = int(self.duration_input.text())
        velocity = int(self.velocity_input.text())
        x = float(self.x_input.text().replace(",", "."))
        y = float(self.y_input.text().replace(",", "."))
        z = float(self.z_input.text().replace(",", "."))
        heading = np.radians(int(self.heading.text()))
        
        point = np.array([[x], [y], [z]])
        try:
            event = FlightEvent(start_time=0, end_time=end_time, velocity=velocity, direction=FlightEvent.Direction.NONE, addon=FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE, 100, 1))
            self.path_changed.emit(FlightPath(initial_position=point, start_time=0, end_time=end_time, heading=heading, inclination=0, flight_events=[event]))
        except AssertionError as e:
            self.event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return

    def __cancel_path(self):
        self.hide()