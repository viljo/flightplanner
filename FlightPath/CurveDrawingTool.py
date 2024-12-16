from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor
from qgis.gui import QgsMapTool, Qgis, QgisInterface, QgsMapMouseEvent, QgsRubberBand
from qgis.core import QgsPoint, QgsPointXY, QgsMapLayer
from FlightPath import FlightPath, FlightEvent
from .Widgets import FlightChartWidget, FlightEventDockWidget, FirstPathWidget
import numpy as np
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
        self.first_path_widget = None
        self.first_path_velocities = {}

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
        self.gantt_chart.path_changed.connect(lambda: self.__render_path())
        self.iface.mapCanvas().currentLayerChanged.connect(self.__set_current_layer)

        self.gantt_chart.log_message.connect(self.__write_log_message__)
        self.event_dock_widget.event_input_failed.connect(self.__write_log_message__)

    def pathIsInitialized(self, id:str):
        return id in self.first_path_velocities
    
    def initializePath(self, id:str, velocity):
        self.first_path_velocities[id] = velocity
    
    def pathVelocity(self, id:str) -> float | np.ndarray[np.float64, np.dtype[np.float64]]:
        return self.first_path_velocities[id]

    def __selectedEventChanged__(self, event: FlightEvent | None):
        """
        Handle a click on a flight event.
        Args:
            event (FlightEvent): The clicked flight event.
        """
        self.event_dock_widget.load_event(event)
        self.__highlight_event_on_map(event)

    def __set_current_layer(self, layer: QgsMapLayer):
        """
        Set the current layer to the given layer.
        """
        self.gantt_chart.set_current_id(layer.id())
        self.gantt_chart.refresh(layer.name())
        self.event_dock_widget.refresh()
        self.__highlight_event_on_map(None)
        if not self.pathIsInitialized(layer.id()):
            self.event_dock_widget.hide()

    def __write_log_message__(self, messageLevel: Qgis.MessageLevel, error_message: str) -> None:
        """
        Write an error message to the QGIS message bar.
        """
        self.iface.messageBar().pushMessage(error_message, level=messageLevel)

    def __render_path(self):
        """
        Render a flight path on the map canvas.
        """
        self.gantt_chart.render(self.iface.mapCanvas().currentLayer())
        self.gantt_chart.refresh(self.iface.mapCanvas().currentLayer().name())

    def __add_first_path(self, path: FlightPath) -> None:
        """Add a new FlightPath to the Gantt chart.

        Note:
            This method is called when the user has finished drawing the first path.
        Args:
            path (FlightPath): The new FlightPath to add.
        """
        id = self.iface.mapCanvas().currentLayer().id()
        self.gantt_chart.set_current_id(id)
        if self.pathIsInitialized(id):
            self.__write_log_message__(Qgis.MessageLevel.Critical, f"id {id} already exists")
            return
        self.initializePath(id ,path.flight_events[0].velocity)
        self.gantt_chart.add_event(path.flight_events[0], path.initial_position)
        self.iface.mapCanvas().window().addDockWidget(Qt.BottomDockWidgetArea, self.gantt_chart)
        self.iface.mapCanvas().window().addDockWidget(Qt.RightDockWidgetArea, self.event_dock_widget)
        self.event_dock_widget.show()

    def __add_new_event(self, flight_event: FlightEvent) -> None:
        """Adds a new FlightEvent to the Gantt chart, setting the velocity of the event to the velocity of the first FlightPath.
        Args:
            flight_event (FlightEvent): The new FlightEvent to add.
        Asserts:
            self.pathIsInitialized(id): The first FlightPath must be created before adding events.
        """
        # Example logic to add a new event to the first FlightPath (customize as needed)
        self.gantt_chart.set_current_id(self.iface.mapCanvas().currentLayer().id())
        id = self.gantt_chart.currentId()
        assert self.pathIsInitialized(id), "Current ID must be in first path created."
        flight_event.velocity = self.pathVelocity(id)
        self.gantt_chart.add_event(flight_event)

    def __highlight_event_on_map(self, event: FlightEvent | None) -> None:
        """Highlight a segment on the map canvas when an event is hovered."""
        if not event:
            # Clear highlight when mouse leaves event area
            self.highlight_band.hide()
            self.iface.mapCanvas().refresh()
            return
        
        # Define geometry based on event's position data
        path = self.gantt_chart.path()
        if event not in path or not event.isActive:
            self.__highlight_event_on_map(None)
            return
        self.highlight_band.reset()
        for e in path:
            if e is event:
                self.highlight_band.addGeometry(e.as_geometry())
                break
        self.iface.mapCanvas().refresh()


    def canvasPressEvent(self, e: QgsMapMouseEvent):
        """
        Handle mouse press events.
        """
        if e.button() == Qt.LeftButton:
            # Get the clicked position
            transformed_point = self.canvas().getCoordinateTransform()
            if transformed_point is None:
                return
            point = QgsPoint(transformed_point.toMapCoordinates(e.pos()))
            point.setZ(1000.0)
            # print(point, e.pos(), e.mapPoint())
            if not self.pathIsInitialized(self.gantt_chart.currentId()):
                if self.first_path_widget is None:
                    self.first_path_widget = FirstPathWidget(point)
                    self.first_path_widget.path_changed.connect(self.__add_first_path)
                    self.first_path_widget.event_input_failed.connect(self.__write_log_message__)
                    self.iface.mapCanvas().window().addDockWidget(Qt.RightDockWidgetArea, self.first_path_widget)
                else:
                    self.first_path_widget.setPoint(point)
                    self.first_path_widget.show()
    