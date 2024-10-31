# This Python file uses the following encoding: utf-8

from qgis.PyQt.QtCore import Qt, QPointF
from qgis.PyQt.QtWidgets import QDockWidget, QListWidget, QVBoxLayout, QUndoCommand, QUndoStack, QLabel, QDialog
from qgis.gui import QgsMapTool, QgsRubberBand, QgsMapMouseEvent
from qgis.core import QgsPointXY, QgsPoint
import math
import datetime
from enum import StrEnum
from curvesettings_dialog import CurveSettingsDialog
from FlightPath import FlightPath, calculate_curve


class CurveDrawingTool(QgsMapTool):
    """Used to create flight paths."""

    class PointCommand(QUndoCommand):
        """A PointCommand is used to log commands to an UndoStack."""

        class Type(StrEnum):
            """The type of point command."""

            Add = "Add"
            Remove = "Remove"
            Modify = "Modify"


        def __init__(self, points: list[QgsPoint], tool: QgsMapTool, type: Type, ts: datetime.datetime):
            """
            Create a point command.

            Parameters:
            points (list[QgsPoint]): The points to add.
            tool (QgsMapTool): The tool to apply the command to.
            type (Type): The type of command.
            ts (datetime.datetime): The timestamp of the command.
            """

            super().__init__()
            self.points = points
            self.tool = tool
            self.type = type
            self.ts_str = ts.strftime("%H:%M:%S")
            self.old_points = tool.points.copy()
            self.setText(f"{self.ts_str} {self.type.name} Point ({len(points)} total)")

        def undo(self):
            """Undo the last added point."""
            self.tool.setPoints(self.old_points)

        def redo(self):
            """Redo the addition of the last point."""
            self.tool.setPoints(self.points)

    def __init__(self, canvas):
        """Initialize the curve drawing tool.

        Parameters:
        canvas (QgsMapCanvas): The map canvas to draw on.
        """
        QgsMapTool.__init__(self, canvas)
        self.canvas = canvas
        self.points = []  # List to store clicked points (control points)
        self.flight_path = None
        self.rubberBand = QgsRubberBand(canvas)
        self.rubberBand.setColor(Qt.red)
        self.rubberBand.setWidth(2)
        self.dragging_point_index = -1  # Track which control point is being dragged
        self.tolerance = 10  # Tolerance for clicking near a control point for dragging

        self.undo_stack = QUndoStack()  # Initialize undo stack
        self.history_dock_widget = self.__createHistoryDockWidget()  # Create history widget

        self.angle_dock_widget = self.__createAngleDockWidget()
        self.curve_settings_dialog = CurveSettingsDialog(self.canvas)

    def canvasPressEvent(self, e: QgsMapMouseEvent):
        """Override default tool implementation."""
        point = QgsPoint(e.mapPoint())
        clicked_point_index = self.__findControlPoint(point)

        if e.button == Qt.RightButton:
            print("Right mouse")
        elif e.button == Qt.LeftButton:
            if clicked_point_index is not None:
                # Start dragging the selected control point
                self.dragging_point_index = clicked_point_index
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

            final_pos = QgsPoint(self.toMapCoordinates(e.pos()))
            if self.points:
                # show dialog with the curve settings
                if self.flight_path is not None:
                    cd = self.flight_path.get_curve_params(final_pos)
                    if cd is not None:
                        self.curve_settings_dialog.setCurveData(cd, self.curve_settings_dialog.settings.layerColor)

            self.curve_settings_dialog.show()
            if self.curve_settings_dialog.exec_() == QDialog.Accepted:
                if self.curve_settings_dialog.isValid():
                    curve, _ = calculate_curve(final_pos, self.curve_settings_dialog.cd)
                    if self.flight_path is None:
                        self.flight_path = FlightPath(curve, self.curve_settings_dialog.settings.layerColor, self.curve_settings_dialog.settings.velocity )
                    else:
                        self.flight_path.add_segment(final_pos, self.curve_settings_dialog.cd)
                    self.points.extend(curve.points())
                    self.__drawTrack(self.flight_path)
                    self.undo_stack.push(
                        self.PointCommand(
                            curve.points(),
                            self,
                            self.PointCommand.Type.Add,
                            datetime.datetime.now())
                    )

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
        for segment in ts.segments:
            points.extend(segment.curve.points())
        self.__drawCurve(points)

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
