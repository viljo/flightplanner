from qgis.PyQt.QtCore import Qt
from qgis.gui import QgsMapTool, Qgis, QgisInterface, QgsMapMouseEvent
from qgis.core import QgsGeometry, QgsPoint
from FlightPath import FlightPath, FlightEvent
from .Widgets import FlightChartWidget, FlightEventDockWidget, FirstPathWidget
class CurveDrawingTool(QgsMapTool):
    """Used to create flight paths."""
    def __init__(self, iface: QgisInterface):
        """
        Initialize the curve drawing tool.

        Args:
            canvas (QgsMapCanvas): The map canvas to draw on.
        """
        super().__init__(iface.mapCanvas())
        self.iface = iface
        self.first_path_created = False
        self.first_path_widget = None

        self.event_dock_widget = FlightEventDockWidget()
        self.gantt_chart = FlightChartWidget(self.iface.mapCanvas())

        # Connect signals
        self.gantt_chart.event_clicked.connect(self.event_dock_widget.load_event)  # From Gantt chart widget
        self.event_dock_widget.event_saved.connect(self.gantt_chart.add_event)
        self.event_dock_widget.event_modified.connect(self.gantt_chart.refresh_display)

        self.gantt_chart.time_range_changed.connect(self.__render_path)
        self.event_dock_widget.event_saved.connect(self.__render_path)
        self.event_dock_widget.event_modified.connect(self.__render_path)

        self.event_dock_widget.event_input_failed.connect(self.__write_error_message)

    def __write_error_message(self, messageLevel: Qgis.MessageLevel, error_message: str) -> None:
        """
        Write an error message to the QGIS message bar.
        """
        self.iface.messageBar().pushMessage(error_message, level=messageLevel)

    def __render_path(self):
        """
        Render a flight path on the map canvas.
        """
        self.gantt_chart.render(self.iface.mapCanvas().currentLayer())

    def __add_first_path(self, path: FlightPath) -> None:
        """Add a new FlightPath to the Gantt chart.

        Note:
            This method is called when the user has finished drawing the first path.
        Args:
            path (FlightPath): The new FlightPath to add.
        """
        if self.first_path_created:
            return
        self.gantt_chart.add_event(path.flight_events[0], path.initial_position)
        self.first_path_created = True
        self.iface.mapCanvas().window().addDockWidget(Qt.RightDockWidgetArea, self.event_dock_widget)
        self.iface.mapCanvas().window().addDockWidget(Qt.BottomDockWidgetArea, self.gantt_chart)

    def add_new_event(self, start_time: int, end_time: int, dt: float, velocity:int, angle: float, direction: FlightEvent.Direction, active: bool) -> None:
        """Add a new FlightEvent to the selected FlightPath.
        Args:
            start_time (int): The start time of the event.
            end_time (int): The end time of the event.
            dt (float): The time step of the event.
            velocity (int): The velocity of the event.
            angle (float): The angle of the event.
            direction (FlightEvent.Direction): The direction of the event.
            active (bool): Whether the event is active.
        """
        # Example logic to add a new event to the first FlightPath (customize as needed)
        try:
            new_event = FlightEvent(start_time=start_time, end_time=end_time, dt=dt, velocity=velocity, theta=angle, direction=direction, isActive=active)
            self.gantt_chart.add_event(new_event)
        except AssertionError as e:
            self.__write_error_message(Qgis.MessageLevel.Critical, f"Error adding event: {e}")

    def highlight_event_on_map(self, event):
        """Highlight a segment on the map canvas when an event is hovered."""
        if event:
            # Define geometry based on event's position data
            self.highlight_band.setToGeometry(QgsGeometry.fromPolylineXY(event.path_segment), None)
            self.highlight_band.show()
        else:
            # Clear highlight when mouse leaves event area
            self.highlight_band.hide()

    def select_event_on_map(self, event):
        """Highlight a segment persistently on the map canvas when an event is clicked."""
        # Clear previous highlights and reapply for clicked event
        self.highlight_band.setToGeometry(QgsGeometry.fromPolylineXY(event.path_segment), None)
        self.highlight_band.setColor(QColor(255, 0, 0, 150))  # Change to red for clicked highlight
        self.highlight_band.show()


    def canvasPressEvent(self, e: QgsMapMouseEvent):
        """
        Handle mouse press events.
        """
        if e is None:
            return
        if e.button() == Qt.LeftButton:
            # Get the clicked position
            transformed_point = self.canvas().getCoordinateTransform()
            if transformed_point is None:
                return
            point = QgsPoint(transformed_point.toMapCoordinates(e.pos()))
            point.setZ(1000.0)
            # print(point, e.pos(), e.mapPoint())
            if not self.first_path_created:
                if self.first_path_widget is None:
                    self.first_path_widget = FirstPathWidget(point)
                    self.first_path_widget.path_changed.connect(self.__add_first_path)
                    self.first_path_widget.event_input_failed.connect(self.__write_error_message)
                    self.iface.mapCanvas().window().addDockWidget(Qt.RightDockWidgetArea, self.first_path_widget)
                else:
                    self.first_path_widget.setPoint(point)
                    self.first_path_widget.show()
    