from qgis.PyQt.QtGui import QColor, QPainter, QDoubleValidator, QIntValidator
from qgis.PyQt.QtCore import Qt, QRect, pyqtSignal
from qgis.PyQt.QtWidgets import  QWidget, QVBoxLayout, QHBoxLayout, QRadioButton, QHBoxLayout, QPushButton, QFormLayout, QLineEdit, QCheckBox, QDockWidget, QTableWidget, QHeaderView, QAbstractScrollArea, QButtonGroup, QSpinBox, QLabel
from qgis.core import QgsVectorLayer, QgsPointXY, QgsPoint, QgsLineString, QgsGeometry, QgsFeature
from qgis.gui import QgsDockWidget
import numpy as np
from FlightPath import FlightPath, FlightEvent
  

class Track(QgsGeometry):
    """
    A class representing a track in a flight path.

    This class extends the QgsGeometry class to represent a track in a flight path.
    It provides methods for adding points to the track, calculating the length of the track,
    and converting the track to a QgsLineString object.
    """
    def __init__(self, events: list[FlightEvent], geo: QgsGeometry):
        """
        Initialize a new Track object.

        :param points: A list of QgsPoint objects representing the points in the track.
                       If not provided, an empty track is created.
        """
        assert geo is not None
        super().__init__(geo)
        assert len(events) > 0

        self.__apply_events(events)
        self.__add_time_marker(events[-1].end_time - events[0].start_time, events[0].addon.value)
        # self.__add_labels(event)
    
    def __add_labels(self, event:FlightEvent):
        """
        Add labels to the track.
        """
        duration = event.duration()
        length = self.length()
        points = [self.interpolate(length * (d/duration)).asPoint() for d in range(1, duration + 1)]
        for i, point in enumerate(points):
            text = f"-{i}"
            label_geometry = QgsGeometry.fromPointXY(QgsPointXY(point.x(), point.y()))
            label_geometry.addText(text)
            # Add label to the track geometry
            self.addGeometry(label_geometry)

    def __apply_events(self, events: list[FlightEvent]):
        """
        Apply events to the track.
        """
        total_length = self.length()
        for event in events:
            # Calculate exact proportions based on time segments
            start_proportion = event.start_time / event.N * event.dt
            end_proportion = event.end_time / event.N * event.dt
            
            # Convert proportions to distances along geometry
            start_distance = total_length * start_proportion
            end_distance = total_length * end_proportion

            start_point = self.interpolate(start_distance).asPoint()
            end_point = self.interpolate(end_distance).asPoint()
            _, parts, _ = self.splitGeometry([start_point,end_point], False)
    
            self.addPartGeometry(event.addon.apply(QgsGeometry.collectGeometry(parts)))
        
    def __add_time_marker(self, duration: int, width:float):
        """
        Add a time marker to the track.
        """
        length = self.length()
        points = [self.interpolate(length * (d/duration)).asPoint() for d in range(1, duration + 1)]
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
            self.addPartGeometry(QgsGeometry.fromPolyline(marker_line))
        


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
        self.dt_input = QLineEdit()
        self.heading = QLineEdit()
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
        self.addon_option_width.setValidator(QIntValidator(0, 10000))
        self.addon_option_width.setPlaceholderText("0")

        self.addon_option_count = QSpinBox()
        self.addon_option_count.setRange(1, 10)
        self.addon_option_count.setValue(1)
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
        
        self.velocity = QLineEdit()
        self.velocity.setMaxLength(5)
        self.velocity.setValidator(QIntValidator(0, 10000))
        
        self.dt_input.setMaxLength(5)
        self.dt_input.setValidator(QDoubleValidator(0, 1, 5))

        self.heading.setMaxLength(5)
        self.heading.setValidator(QDoubleValidator(0, 360, 2))

        form_layout.addRow("Start Time:", self.start_time_input)
        form_layout.addRow("End Time:", self.end_time_input)
        form_layout.addRow("Step (dT):", self.dt_input)
        form_layout.addRow("Velocity:", self.velocity)
        form_layout.addRow("Heading:", self.heading)
        form_layout.addRow("Direction:", self.radio_button_layout)
        form_layout.addRow("Banking Angle:", self.banking_angle)
        form_layout.addRow("Addon:", self.addon_radio_layout)
        form_layout.addRow("Addon options:", self.addon_option_layout)
        # form_layout.addRow("Addon width:", self.addon_option_width)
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

        self.__clear()
        self.__update_direction(self.no_turn)
        self.__update_addon(self.no_addon)

    def __update_addon(self, button):
        addon_selected = self.addon_radio_group.id(button) != FlightEvent.AddOn.Option.NONE
        self.addon_option_count.setEnabled(addon_selected)
        self.addon_option_width.setEnabled(addon_selected)
        if not addon_selected:
            self.addon_option_width.setText("0")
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
            self.dt_input.setText(f"{event.dt:1.5f}")
            self.active_checkbox.setChecked(event.isActive)
            v = 0.0
            if isinstance(event.velocity, np.ndarray):
                v = event.velocity[0][0]
            else:
                v = event.velocity
            self.velocity.setText(f"{v:1.2f}")

            self.event_radio_group.button(event.direction).setChecked(True)
            self.addon_radio_group.button(event.addon.option).setChecked(True)
            self.banking_angle.setText(f"{event.theta:1.2f}")
            self.save_button.setText("Update Flight Event")
        else:
            self.__clear()


    def __clear(self):
        self.start_time_input.setText("0")
        self.end_time_input.setText("0")
        self.dt_input.setText("0")
        self.heading.setText("0")
        self.active_checkbox.setChecked(True)
        self.velocity.setText("0")
        self.event_radio_group.button(FlightEvent.Direction.NONE).setChecked(True)
        self.addon_radio_group.button(FlightEvent.AddOn.Option.NONE).setChecked(True)
        self.addon_option_width.setText("0")
        self.addon_option_width.setEnabled(False)
        self.addon_option_count.setValue(0)
        self.addon_option_count.setEnabled(False)
        self.banking_angle.setText("0")
        self.banking_angle.setEnabled(False)
        self.heading.setText("0")
        self.heading.setEnabled(False)
        self.save_button.setText("Create Flight Event")

    def save_event(self):
        """Save the current form data back to the event or create a new one."""
        start_time = int(self.start_time_input.text())
        end_time = int(self.end_time_input.text())
        dt = float(self.dt_input.text().replace(",", "."))
        active = self.active_checkbox.isChecked()
        velocity = float(self.velocity.text().replace(",", "."))
        direction = self.event_radio_group.checkedId()
        banking_angle = float(self.banking_angle.text().replace(",", "."))
        addon_type = self.addon_radio_group.checkedId()
        addon_count = int(self.addon_option_count.text())
        addon_width = float(self.addon_option_width.text())
        addon = FlightEvent.AddOn(addon_type, addon_width, addon_count)
        new_event =  FlightEvent(start_time, end_time, dt, velocity, direction, addon, banking_angle, active)
        if self.current_event:
            # Update existing event
            self.current_event = new_event
            self.event_modified.emit(self.current_event)
            self.load_event(None)  # Clear the form
        else:
            # Create a new FlightEvent
            self.event_saved.emit(new_event)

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
    time_range_changed  = pyqtSignal(int)
    def __init__(self, canvas, flight_paths: list[FlightPath]=[], parent=None):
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
        self.flight_paths = flight_paths  # List of FlightPaths with FlightEvents
        self.time_range_set = False
        self.table = QTableWidget()  # +1 for the merged path
        self.table.setRowCount(1)
        self.main_layout.addWidget(self.table)
        self.table.resizeColumnsToContents()
        self.init_ui()
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.table.resizeColumnsToContents()
        self.table.setColumnWidth(0, self.width() // self.table.columnCount())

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

        # Draw each FlightPath and its events as rectangles
        for row, flight_path in enumerate(self.flight_paths):
            for event in flight_path.get_path():
                self.add_event_rectangle(row, event)

    def add_event(self, event: FlightEvent, point = np.ndarray([3,1])):
        """Add a new event to the table and update the display.

        Args:
            event (FlightEvent): The event to add
            point (np.ndarray([3,1])): Optional point where the event was added. Only used as the start point the first flight path
        """
        # Add event to the first FlightPath for simplicity
        if len(self.flight_paths) > 0:
            self.flight_paths[0].add_event(event)
        else:
            self.table.setColumnCount(event.end_time - event.start_time)

        self.flight_paths.append(FlightPath(initial_position=point, start_time=event.start_time, end_time=event.end_time, heading=event.theta, flight_events=[event]))
        self.table.setRowCount(self.table.rowCount() + 1)
        for row, flight_path in enumerate(self.flight_paths):
            if row == 0:
                continue
            for event in flight_path.flight_events:
                self.add_event_rectangle(row, event)
        self.add_merged_path()

        if not self.time_range_set:
            # The first path was added. Set the time range
            self.time_range_set = True
            self.time_range_changed.emit(event.end_time - event.start_time)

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
    
    
    def add_merged_path(self):
        """
        Adds a merged path to the table display, which represents the combined events from all the flight paths.

        This method iterates through the events in the first flight path (index 0) and adds a rectangle for each
        event in the top row (index 0) of the table. This effectively creates a merged view of all the flight
        events across the different flight paths.
        """

        # Top row (index 0) for the merged path
        # Draw each event in the top row
        for event in self.flight_paths[0].get_path():
            self.add_event_rectangle(0, event, True)
    
    def refresh_display(self, modified_event: FlightEvent):
        for row, flight_path in enumerate(self.flight_paths):
            for event in flight_path.flight_events:
                if event == modified_event:
                    event = modified_event
                    self.add_event_rectangle(row, event)
        self.add_merged_path()
    
    def plot(self):
        self.flight_paths[0].plot()
    
    def render(self, layer: QgsVectorLayer):
        """Render the flight path on the specified layer."""
        layer.dataProvider().truncate()
        lines = []
        for x, _ in self.flight_paths[0].render():
            # print(x)
            line = QgsLineString()
            for p in x.T:
                line.addVertex(QgsPoint(p[0], p[1], p[2]))
            lines.append(QgsGeometry.fromPolyline(line))

        track = Track(self.flight_paths[0].get_path(), QgsGeometry.collectGeometry(lines))
        feature = QgsFeature()
        feature.setGeometry(track)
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
    def __init__(self, event, const: bool = True, parent=None):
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
        # self.mousePressEvent = self.toggle_active_status

    # def enterEvent(self, event):
    #     """Handle mouse enter event to trigger hover highlight."""
    #     self.hovered.emit(self.event)

    # def leaveEvent(self, event):
    #     """Handle mouse leave event to clear hover highlight."""
    #     # self.hovered.emit(None)  # Signal with None to clear highlight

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
        self.event.active = not self.event.isActive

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
        painter.drawText(rect, Qt.AlignVCenter, f"Begin: {self.event.start_time} End: {self.event.end_time} Direction: {self.event.direction}, Addon: {self.event.addon.option}")

class FirstPathWidget(QDockWidget):
    path_changed = pyqtSignal(FlightPath)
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
        self.x_input.setText(f"{point.x():5.2f}")
        self.x_input.setValidator(QDoubleValidator(0, 10000, 5))

        self.y_input = QLineEdit()
        self.y_input.setText(f"{point.y():5.2f}")
        self.y_input.setValidator(QDoubleValidator(0, 10000, 5))

        self.z_input = QLineEdit()
        if point.is3D():
            self.z_input.setText(f"{point.z():5.2f}")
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
        self.heading.setText("0,0")
        self.heading.setValidator(QIntValidator(0, 360))
        layout.addRow("Heading [deg]:", self.heading)

        self.inclination = QLineEdit()
        self.inclination.setText("0,0")
        self.inclination.setValidator(QIntValidator(0, 100))
        layout.addRow("Inclination [deg]:", self.inclination)

        layout.addRow("X", self.x_input)
        layout.addRow("Y", self.y_input)
        layout.addRow("Z", self.z_input)

        layout.addRow("Duration [s]:", self.duration_input)

        self.dt_input = QLineEdit()
        self.dt_input.setText("0,1")
        self.dt_input.setValidator(QDoubleValidator(0, 1, 5))
        layout.addRow("dt [s]:", self.dt_input)

        button_layout = QVBoxLayout()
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
        self.x_input.setText(f"{point.x():5.2f}")
        self.y_input.setText(f"{point.y():5.2f}")
        if point.is3D():
            self.z_input.setText(f"{point.z():5.2f}")
        else:
            self.z_input.setText("0.00")

    def __add_path(self):
        self.hide()
        end_time = int(self.duration_input.text())
        dt = float(self.dt_input.text().replace(",", "."))
        velocity = int(self.velocity_input.text())
        x = float(self.x_input.text().replace(",", "."))
        y = float(self.y_input.text().replace(",", "."))
        z = float(self.z_input.text().replace(",", "."))
        heading = np.radians(float(self.heading.text().replace(",", ".")))
        inclination = np.radians(float(self.inclination.text().replace(",", ".")))
        
        point = np.array([[x], [y], [z]])
        event = FlightEvent(start_time=0, end_time=end_time, dt=dt, velocity=velocity, direction=FlightEvent.Direction.NONE, addon=FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE, 100, 1))
        self.path_changed.emit(FlightPath(initial_position=point, start_time=0, end_time=end_time, heading=heading, inclination=inclination, flight_events=[event]))

    def __cancel_path(self):
        self.hide()