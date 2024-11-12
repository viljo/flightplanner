# This Python file uses the following encoding: utf-8

from qgis.PyQt.QtCore import Qt, QPointF, pyqtSignal
from qgis.PyQt.QtWidgets import QDockWidget, QListWidget, QVBoxLayout, QLabel, QDialog,QFormLayout, QLineEdit, QCheckBox, QButtonGroup, QRadioButton, QPushButton, QWidget, QTableWidget, QHeaderView, QAbstractScrollArea
from qgis.gui import QgsMapTool, QgsRubberBand, QgsMapMouseEvent
from qgis.core import QgsPointXY, QgsPoint
import math
import datetime
from enum import IntEnum
# from curvesettings_dialog import CurveSettingsDialog
from FlightPath import FlightPath, FlightEvent, calculate_curve

class FlightEventDockWidget(QDockWidget):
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
        self.attack_angle_input = QLineEdit()
        self.active_checkbox = QCheckBox("Active")
        self.radio_buttons = QButtonGroup()
        self.left_turn = QRadioButton("Left")
        self.right_turn = QRadioButton("Right")
        self.no_turn = QRadioButton("No turn")
        self.radio_buttons.addItem(self.left_turn)
        self.radio_buttons.addItem(self.right_turn)
        self.radio_buttons.addItem(self.no_turn)
        self.banking_angle = QLineEdit()

        form_layout.addRow("Start Time:", self.start_time_input)
        form_layout.addRow("End Time:", self.end_time_input)
        form_layout.addRow("Step (dT):", self.dt_input)
        form_layout.addRow("Active:", self.active_checkbox)
        form_layout.addRow("Heading:", self.attack_angle_input)
        form_layout.addRow("Banking Angle:", self.banking_angle)
        form_layout.addRow("Direction:", self.radio_buttons)


        layout.addLayout(form_layout)
        # Buttons for saving changes
        self.save_button = QPushButton("Save Flight Event")
        self.cancel_button = QPushButton("Cancel")
        layout.addWidget(self.save_button)
        layout.addWidget(self.cancel_button)

        # Initialize event placeholder
        self.current_event = None  # Holds the current event being edited

        # Connect signals for save and cancel
        self.save_button.clicked.connect(self.save_event)
        self.cancel_button.clicked.connect(self.load_event)

        self.active_checkbox.stateChanged.connect(self.toggle_event_active)

    def toggle_event_active(self):
        if self.current_event:
            self.current_event.active = self.active_checkbox.isChecked()
            self.event_modified.emit(self.current_event)

    def load_event(self, event=None):
        """Load an existing event into the form for editing, or clear for new event."""
        self.current_event = event
        if event:
            self.start_time_input.setText(str(event.start_time))
            self.end_time_input.setText(str(event.end_time))
            self.dt_input.setText(f"{event.dt:1.4f}")
            self.active_checkbox.setChecked(event.active)
            # calculate rotation here?
            # self.attack_angle_input.setText("something")
        else:
            self.start_time_input.clear()
            self.end_time_input.clear()
            self.dt_input.clear()
            self.attack_angle_input.clear()
            self.active_checkbox.setChecked(True)

    def save_event(self):
        """Save the current form data back to the event or create a new one."""
        start_time = int(self.start_time_input.text())
        end_time = int(self.end_time_input.text())
        dt = float(self.dt_input.text())
        active = self.active_checkbox.isChecked()
        rotation = self.attack_angle_input.text() # calculate rotation matrix
        if self.current_event:
            # Update existing event
            self.current_event.start_time = start_time
            self.current_event.end_time = end_time
            self.current_event.dt = dt
            self.current_event.active = active
            self.current_event.rotation_matrix = rotation
            self.event_modified.emit(self.current_event)
            self.load_event(None)  # Clear the form
        else:
            # Create a new FlightEvent
            self.event_saved.emit(FlightEvent(start_time, end_time, dt, rotation, active))

class FlightChartWidget(QTableWidget):
    event_hovered = pyqtSignal(object)  # Signal for main window to handle hover
    event_clicked = pyqtSignal(FlightEvent)  # Signal for main window to handle click
    create_event = pyqtSignal(int) # emit start time of a new event
    def __init__(self,time_range: int, flight_paths: list[FlightPath] = [],  parent=None):
        super().__init__(parent)
        self.flight_paths = flight_paths  # List of FlightPaths with FlightEvents
        self.time_range = time_range  # The total timeline range, e.g., start to end time in minutes
        self.setColumnCount(time_range)  # One column per time unit for simplicity
        self.setRowCount(len(flight_paths) + 1)  # Extra row for the merged path
        self.init_ui()

    def init_ui(self):
        # self.setHorizontalHeaderLabels([str(t) for t in self.time_range])
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setVisible(False)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.setColumnWidth(1,5)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.setShowGrid(False)
        self.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)

        self.itemChanged.connect(self.cell_clicked)

        # Draw each FlightPath and its events as rectangles
        for row, flight_path in enumerate(self.flight_paths):
            for event in flight_path.get_path():
                self.add_event_rectangle(row, event)

    def add_event(self, event: FlightEvent):
        """Add a new event to the table and update the display."""
        # Add event to the first FlightPath for simplicity
        if len(self.flight_paths) > 0:
            self.flight_paths[0].add_event(event)
        self.flight_paths.append(FlightPath([event]))
        self.setRowCount(self.rowCount() + 1)
        # self.add_event_rectangle(1, event)
        for row, flight_path in enumerate(self.flight_paths):
            if row == 0:
                continue
            for event in flight_path.events:
                self.add_event_rectangle(row, event)
        self.add_merged_path()

    def cell_clicked(self, cell):
        """Handle cell click events to trigger the creation of a new event."""
        print(cell.row(), cell.column())
        self.create_event.emit(cell.column())

    def add_event_rectangle(self, row: int, event: FlightEvent):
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
        self.setSpan(row, start_col, 1, span)
        event_widget = FlightEventWidget(event)
        self.setCellWidget(row, start_col, event_widget)

        # Connect signals for hover and click actions
        event_widget.hovered.connect(self.event_hovered)
        event_widget.clicked.connect(self.event_clicked)

    def add_merged_path(self):
        # Top row (index 0) for the merged path
        # combined_events = FlightPath()
        # for flight_path in self.flight_paths:
        #     for event in flight_path.get_path():
        #         combined_events.add_event(event)

        # Draw each event in the top row
        for event in self.flight_paths[0].get_path():
            self.add_event_rectangle(0, event)
    
    def refresh_display(self, modified_event: FlightEvent):
        for row, flight_path in enumerate(self.flight_paths):
            for event in flight_path.events:
                if event == modified_event:
                    event = modified_event
                    self.add_event_rectangle(row, event)
            # self.add_merged_path()
        self.add_merged_path()
                # self.add_event_rectangle(row, event)
        # Update the Gantt chart view and re-render the flight path
        # self.gantt_chart_widget.refresh_table_display()
        # self.flight_path_renderer.render()
    
    def render(self, context, layer):
        """Render the flight path on the specified layer."""
        # Clear existing features
        layer.startEditing()
        layer.dataProvider().truncate()
        layer.commitChanges()

        # points = []

        #         main_line_symbol = QgsSymbol.defaultSymbol(self.layer.geometryType())
#         main_line_symbol.setColor(QColor("white"))

        tick_symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        tick_symbol.setColor(self.color)

        # Create categories for the renderer
        categories = [
            QgsRendererCategory(0, main_line_symbol, "Main Line"),
            QgsRendererCategory(1, tick_symbol, "Ticks")
        ]

        # Create the categorized renderer
        renderer = QgsCategorizedSymbolRenderer("type", categories)
        layer.setRenderer(renderer)

        
        # Render main flight path a line feature
        for event in self.flight_paths[0].get_path():
            # Create a feature for each event
            pass
        context.mapCanvas().refresh()
            
class FlightEventWidget(QWidget):
    hovered = pyqtSignal(object)
    clicked = pyqtSignal(FlightEvent)
    def __init__(self, event, parent=None):
        super().__init__(parent)
        self.event = event
        self.setMinimumHeight(20)  # Adjust height based on visual requirements
        self.active_color = QColor(100, 150, 255) if event.active else QColor(200, 200, 200)
        self.update_color()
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
        self.clicked.emit(self.event)

    def toggle_active_status(self, event):
        # Toggle the event's active state and update the color
        self.event.active = not self.event.active
        self.update_color()
        self.update()  # Redraw the widget with the new color

        # Signal to the main Gantt chart to refresh merged path
        # self.clicked.emit(self.event)  # Recalculate and redraw the merged path

    def update_color(self):
        # Update color based on active state
        self.active_color = QColor(100, 150, 255) if self.event.active else QColor(200, 200, 200)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw rectangle to represent the FlightEvent duration
        rect = QRect(0, 0, self.width(), self.height())
        painter.setBrush(self.active_color)
        painter.drawRect(rect)
        
        # Optional: add text label for event details (start time or duration)
        painter.setPen(Qt.black)
        painter.drawText(rect, Qt.AlignVCenter, f"{self.event.start_time}-{self.event.end_time}")

# class FlightPathWidget(QDockWidget):
#     """A dock widget for displaying flight paths."""

#     def __init__(self, parent=None):
#         """Initialize the flight path widget."""
#         super().__init__(parent)
#         self.setWindowTitle("Flight Paths")
#         self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
#         self.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable)
#         self.list_widget = QListWidget()
#         self.setWidget(self.list_widget)

#     def addFlightPath(self, flight_path: FlightPath):
#         """Add a flight path to the list widget."""
#         self.list_widget.addItem(flight_path)



class CurveDrawingTool(QgsMapTool):
    """Used to create flight paths."""

    def __init__(self, canvas):
        """Initialize the curve drawing tool.

        Parameters:
        canvas (QgsMapCanvas): The map canvas to draw on.
        """
        QgsMapTool.__init__(self, canvas)
        self.canvas = canvas
        self.points = []  # List to store clicked points (control points)
        # self.flight_path = None
        self.rubberBand = QgsRubberBand(canvas)
        self.rubberBand.setColor(Qt.red)
        self.rubberBand.setWidth(2)
        self.dragging_point_index = -1  # Track which control point is being dragged
        self.tolerance = 10  # Tolerance for clicking near a control point for dragging

        # self.undo_stack = QUndoStack()  # Initialize undo stack
        # self.history_dock_widget = self.__createHistoryDockWidget()  # Create history widget

        # self.angle_dock_widget = self.__createAngleDockWidget()
        # self.curve_settings_dialog = CurveSettingsDialog(self.canvas)
        self.flight_chart = None
        self.flight_event_widget = FlightEventDockWidget()
       
        # self.flight_event_widget.hide()
        # self.flight_chart.create_event.connect(self.create_event)

    def canvasPressEvent(self, e: QgsMapMouseEvent):
        """Override default tool implementation."""
        pass
        # point = QgsPoint(e.mapPoint())
        # # clicked_point_index = self.__findControlPoint(point)

        # if e.button == Qt.RightButton:
        #     print("Right mouse")
        # elif e.button == Qt.LeftButton:
        #     if clicked_point_index is not None:
        #         # Start dragging the selected control point
        #         self.dragging_point_index = clicked_point_index
        # select if line clicked?

    def canvasReleaseEvent(self, e: QgsMapMouseEvent):
        """Stop dragging when the mouse is released."""
        if self.dragging_point_index != -1:
            # Add dragging to the undo stack
            self.undo_stack.push(
                self.PointCommand(
                    self.points,
                    self,
                    self.PointCommand.Type.Modify,
                    datetime.datetime.now()))
            self.dragging_point_index = -1
        else:

            def setupUi(self, event: FlightEvent, pos):
                flight_path = FlightPath(pos, [])
                self.flight_chart = FlightChartWidget(event.end_time-event.end_time)
                self.flight_event_widget.event_saved.connect(self.flight_chart.add_event)

            final_pos = QgsPoint(self.toMapCoordinates(e.pos()))
            print(final_pos)
            if self.flight_chart is None:
                self.flight_event_widget.show()
                self.flight_event_widget.event_saved.connect(lambda: setupUi(self, event, final_pos))


                
            # if self.points:
            #     # show dialog with the curve settings
            #     if self.flight_path is not None:
            #         cd = self.flight_path.get_flight_event(final_pos)
            #         if cd is not None:
            #             self.curve_settings_dialog.setCurveData(cd, self.curve_settings_dialog.settings.layerColor)

            # self.curve_settings_dialog.show()
            # if self.curve_settings_dialog.exec_() == QDialog.Accepted:
            #     if self.curve_settings_dialog.isValid():
            #         curve, _ = calculate_curve(final_pos, self.curve_settings_dialog.cd)
            #         if self.flight_path is None:
            #             self.flight_path = FlightPath(curve, self.curve_settings_dialog.settings.layerColor, self.curve_settings_dialog.settings.velocity )
            #         else:
            #             self.flight_path.add_segment(final_pos, self.curve_settings_dialog.cd)
            #         self.points.extend(curve.points())
            #         self.__drawTrack(self.flight_path)
            #         self.undo_stack.push(
            #             self.PointCommand(
            #                 curve.points(),
            #                 self,
            #                 self.PointCommand.Type.Add,
            #                 datetime.datetime.now())
            #         )

    def __findControlPoint(self, point: QgsPoint) -> QgsPoint | None:
        """Find the index of the control point near the clicked location (if any)."""
        for control_point in self.points:
            if self.__isClose(point, control_point):
                return control_point
        return None

    def __isClose(self, p1: QgsPoint, p2: QgsPoint) -> bool:
        """Check if two points  are within a certain tolerance."""
        distance = p1.distance(p2)
        return distance <= self.tolerance

    def __drawTrack(self, ts: FlightPath):
        """
        Draw the flight path on the map canvas.

        Parameters:
        ts (FlightPath): The flight path to draw.
        """

        points = []
        # for segment in ts.events:
        #     points.extend(segment.curve.points())
        # self.__drawCurve(points)

    def __drawCurve(self, points):
        """Draw a curve using the points."""
        self.rubberBand.reset()
        for p in points:
            self.rubberBand.addPoint(QgsPointXY(p), False)
        self.rubberBand.show()

    def __calculateLastSegmentAngle(self, points) -> float | None:
        """
        Calculate the angle of the last curve segment in degrees.

        Parameters:
        points (list[QgsPoint]): The list of points representing the curve.
        Returns:
        float: The angle of the last segment in degrees or None if the angle cannot be calculated.
        """


        if len(points) < 3:
            return None  # Need at least three points to form two lines
        # Get the last three points
        p1 = points[-3]  # Third-last point
        p2 = points[-2]  # Second-last point
        p3 = points[-1]  # Last point

        # Create vectors for the last two lines
        v1 = (p2.x() - p1.x(), p2.y() - p1.y())  # Vector between p1 and p2
        v2 = (p3.x() - p2.x(), p3.y() - p2.y())  # Vector between p2 and p3

        # Calculate the dot product of v1 and v2
        dot_product = v1[0] * v2[0] + v1[1] * v2[1]

        # Calculate the magnitudes (lengths) of v1 and v2
        mag_v1 = math.sqrt(v1[0] ** 2 + v1[1] ** 2)
        mag_v2 = math.sqrt(v2[0] ** 2 + v2[1] ** 2)

        if mag_v1 == 0 or mag_v2 == 0:
            return None  # Avoid division by zero

        # Calculate the cosine of the angle
        cos_theta = dot_product / (mag_v1 * mag_v2)

        # Clamp the cosine value to avoid numerical errors outside the valid range [-1, 1]
        cos_theta = max(-1.0, min(1.0, cos_theta))
        # Calculate the angle in radians and then convert to degrees
        angle_radians = math.acos(cos_theta)
        angle_degrees = math.degrees(angle_radians)

        return angle_degrees

    def __updateAngleDock(self, points):
        """Update the dock widget with the last segment's angle."""
        if not self.angle_dock_widget:
            self.angle_dock_widget = self.createAngleDockWidget()

        angle = self.__calculateLastSegmentAngle(points)
        if angle is not None:
            self.angle_label.setText(f"Angle: {angle:.2f}°")

    def __createAngleDockWidget(self):
        """Create and display the docked widget for showing angles."""
        dock = QDockWidget("Curve Segment Angle", self.canvas)
        dock.setAllowedAreas(Qt.BottomDockWidgetArea)

        self.angle_label = QLabel("Angle: 0°")
        layout = QVBoxLayout()
        layout.addWidget(self.angle_label)

        widget = self.canvas.window()
        widget.addDockWidget(Qt.RightDockWidgetArea, dock)

        # Setting the layout to the dock widget
        content = QLabel()
        content.setLayout(layout)
        dock.setWidget(content)

        return dock

    def undo(self):
        """Undo the last action."""
        self.undo_stack.undo()

    def redo(self):
        """Redo the last undone action."""
        self.undo_stack.redo()

    def setPoints(self, points):
        """Set the points and update the rubber band."""
        self.points = points
        self.__drawCurve(self.points)

    def __updateHistoryDock(self):
        """Update the history dock widget to reflect the current undo stack."""
        self.history_list_widget.clear()

        # Populate history with all the undo stack actions
        for i in range(self.undo_stack.count()):
            command = self.undo_stack.command(i)
            self.history_list_widget.addItem(command.text())

        # Highlight the current state in the undo stack
        self.history_list_widget.setCurrentRow(self.undo_stack.index())

    def __createHistoryDockWidget(self):
        """Create and display the docked widget for showing undo/redo history."""
        dock = QDockWidget("Undo/Redo History", self.canvas)
        dock.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)

        # Create a QListWidget to display the history
        self.history_list_widget = QListWidget()

        layout = QVBoxLayout()
        layout.addWidget(self.history_list_widget)

        # Set layout to the dock widget
        widget = self.canvas.window()
        widget.addDockWidget(Qt.RightDockWidgetArea, dock)
        content = QListWidget()
        content.setLayout(layout)
        dock.setWidget(content)

        return dock

# if __name__ == "__main__":
#     pass
