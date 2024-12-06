from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor
from qgis._gui import QgsRubberBand
from qgis.gui import QgsMapCanvas, QgsMapTool, QgsMapMouseEvent, QgisInterface
from qgis.core import QgsGeometry, QgsPoint, QgsPointXY, QgsVectorLayer, QgsProject
from qgis.utils import Qgis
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
        self.first_path_velocity = None

        self.event_dock_widget = FlightEventDockWidget()
        self.gantt_chart = FlightChartWidget(iface.mapCanvas())
        self.highlight_band = QgsRubberBand(iface.mapCanvas())
        self.highlight_band.setColor(QColor("green"))  # Change to red for clicked highlight
        self.highlight_band.setWidth(5)


        # Connect signals
        self.gantt_chart.event_selected.connect(self.__selectedEventChanged__)  # From Gantt chart widget
        self.gantt_chart.event_deselected.connect(self.__selectedEventChanged__)  # From Gantt chart widget
        # From Gantt chart widget
        self.event_dock_widget.event_saved.connect(self.__add_new_event)
        self.event_dock_widget.event_saved.connect(self.__render_path)

        self.gantt_chart.time_range_changed.connect(self.__render_path)

        self.event_dock_widget.event_modified.connect(self.__render_path)
        self.event_dock_widget.event_modified.connect(self.__selectedEventChanged__)

    def __selectedEventChanged__(self, event: FlightEvent | None):
        """
        Handle a click on a flight event.
        Args:
            event (FlightEvent): The clicked flight event.
        """
        self.event_dock_widget.load_event(event)
        self.__highlight_event_on_map(event)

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
        self.first_path_velocity = path.flight_events[0].velocity
        self.first_path_created = True
        self.iface.mapCanvas().window().addDockWidget(Qt.RightDockWidgetArea, self.event_dock_widget)
        self.iface.mapCanvas().window().addDockWidget(Qt.BottomDockWidgetArea, self.gantt_chart)

    def __add_new_event(self, flight_event: FlightEvent) -> None:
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
        assert self.first_path_created, "First path must be created before adding events."
        flight_event.velocity = self.first_path_velocity
        self.gantt_chart.add_event(flight_event)

    def __highlight_event_on_map(self, event: FlightEvent | None) -> None:
        """Highlight a segment on the map canvas when an event is hovered."""
        if not event:
            # Clear highlight when mouse leaves event area
            self.highlight_band.hide()
            self.iface.mapCanvas().refresh()
            return
        
        # Define geometry based on event's position data
        path = self.gantt_chart.flight_paths[0].get_path()
        if event not in path or not event.isActive:
            self.__highlight_event_on_map(None)
            return
        start_point = QgsPointXY(event.initial_position[0], event.initial_position[1])
        self.highlight_band.reset()
        for e in path:
            if e is not event:
                continue
            x, _ = e.render_function()
            self.highlight_band.addPoint(start_point)
            for p in x.T:
                self.highlight_band.addPoint(QgsPointXY(p[0], p[1]), False)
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
    