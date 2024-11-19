from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.gui import QgsMapCanvas, QgsMapTool, QgsMapMouseEvent
from qgis.core import QgsGeometry, QgsPoint,QgsVectorLayer, QgsProject
from FlightPath import FlightPath, FlightEvent
from .Widgets import FlightChartWidget, FlightEventDockWidget, FirstPathWidget
class CurveDrawingTool(QgsMapTool):
    """Used to create flight paths."""
    def __init__(self, canvas: QgsMapCanvas):
        """
        Initialize the curve drawing tool.

        Args:
            canvas (QgsMapCanvas): The map canvas to draw on.
        """
        super().__init__(canvas)
        self.first_path_created = False
        self.first_path_widget = None

        self.event_dock_widget = FlightEventDockWidget()
        self.gantt_chart = FlightChartWidget(self.canvas())
        self.highlight_band = QgsRubberBand(self.canvas())
        self.highlight_band.setColor(QColor("green"))  # Change to red for clicked highlight
        self.highlight_band.setWidth(5)


        # Connect signals
        self.gantt_chart.event_clicked.connect(self.__event_clicked)  # From Gantt chart widget
        self.event_dock_widget.event_saved.connect(self.gantt_chart.add_event)
        self.event_dock_widget.event_modified.connect(self.gantt_chart.refresh_display)

        self.gantt_chart.time_range_changed.connect(self.__render_path)
        self.event_dock_widget.event_saved.connect(self.__render_path)
        self.event_dock_widget.event_modified.connect(self.__render_path)

    def __event_clicked(self, event: FlightEvent):
        """
        Handle a click on a flight event.
        Args:
            event (FlightEvent): The clicked flight event.
        """
        self.event_dock_widget.load_event(event)
        self.__highlight_event_on_map(event)

    def __render_path(self):
        """
        Render a flight path on the map canvas.
        """
        self.gantt_chart.render(self.canvas().currentLayer())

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
        self.canvas().window().addDockWidget(Qt.BottomDockWidgetArea, self.gantt_chart)

    def __highlight_event_on_map(self, event: FlightEvent):
        """Highlight a segment on the map canvas when an event is selected."""
        if not event or not event.isActive:
            self.highlight_band.reset()
            self.highlight_band.hide()
            self.canvas().refresh()
            return
        
        # Define geometry based on event's position data
        path = self.gantt_chart.flight_paths[0].get_path()
        start_point = QgsPointXY(event.initial_position[0], event.initial_position[1])
        if event not in path:
            print("Event not in path")
            return
        for e in path:
            if e == event:
                self.highlight_band.reset()
                x, _ = e.render_function()
                self.highlight_band.addPoint(start_point)
                for p in x.T:
                    self.highlight_band.addPoint(QgsPointXY(p[0], p[1]), False)
        # self.highlight_band.setToGeometry(QgsGeometry.fromPolylineXY(event.path_segment), self.canvas().currentLayer())
        self.highlight_band.show()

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
                    self.canvas().window().addDockWidget(Qt.RightDockWidgetArea, self.first_path_widget)
                else:
                    self.first_path_widget.setPoint(point)
                    self.first_path_widget.show()
    