"""
CurveDrawingTool Module
This module provides the CurveDrawingTool class, which is used to create and manage flight paths on a QGIS map canvas.
It includes functionality for initializing paths, handling flight events, 
rendering paths, and highlighting events on the map.
Classes:
    CurveDrawingTool: A QGIS map tool for drawing and managing flight paths.
Usage:
    This module is intended to be used as a QGIS plugin for creating and managing flight paths.
            iface (QgisInterface): The QGIS interface instance.
    """
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor
from qgis.gui import QgsMapTool, Qgis, QgisInterface, QgsMapMouseEvent, QgsRubberBand
from qgis.core import QgsPoint, QgsMapLayer, QgsGeometry
from FlightPath import FlightPath, FlightEvent
from .Widgets.FlightEventTimeline import FlightEventTimeline
from .Widgets.FlightEventEditor import FlightEventEditor
from .Widgets.FlightPathEditor import FlightPathEditor


class CurveDrawingTool(QgsMapTool):
    """Used to create flight paths."""

    def __init__(self, iface: QgisInterface):
        """
        Initialize the curve drawing tool.

        Args:
            iface (QgisInterface): The interface to the rest of the application.
        """
        canvas = iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        super().__init__(canvas)
        self.iface = iface
        self.path_editor = None
        # list of layer IDs for layers containing paths
        self.layers_with_path: list[str] = []

        self.event_dock_widget = None
        self.gantt_chart = None
        self.highlight_band = QgsRubberBand(canvas)
        # Change to green for clicked highlight
        self.highlight_band.setColor(QColor("green"))
        self.highlight_band.setWidth(5)
        canvas.currentLayerChanged.connect(self.__set_current_layer)

    def __lazy_load_objects(self):
        """Connect signals to event handlers."""

        if self.event_dock_widget and self.gantt_chart:
            return
        self.event_dock_widget = FlightEventEditor()
        self.gantt_chart = FlightEventTimeline()

        self.gantt_chart.eventSelectionChanged.connect(
            self.__eventSelectionChanged__)
        self.event_dock_widget.event_saved.connect(self.__add_new_event)
        self.event_dock_widget.event_saved.connect(self.__render_path)

        self.gantt_chart.time_range_changed.connect(self.__render_path)

        self.event_dock_widget.event_modified.connect(
            self.__modify_event)
        self.event_dock_widget.event_removed.connect(self.__remove_event)
        self.gantt_chart.path_changed.connect(self.__render_path)

        self.gantt_chart.log_message.connect(self.__write_log_message__)
        self.event_dock_widget.event_input_failed.connect(
            self.__write_log_message__)
        self.gantt_chart.eventAddEventBefore.connect(
            self.event_dock_widget.prefill_event_time_before)
        self.gantt_chart.eventAddEventAfter.connect(
            self.event_dock_widget.prefill_event_time_after)

    def __modify_event(self, event: FlightEvent):
        """Modify the selected event."""
        assert self.gantt_chart is not None
        self.gantt_chart.modify_event(event)
        self.__render_path()
        self.__eventSelectionChanged__(None)

    def pathIsInitialized(self, layer_id: str):
        """Check if a path has been initialized for the given layer ID."""
        return layer_id in self.layers_with_path

    def initializePath(self, layer_id: str):
        """Initialize a path for the given layer ID."""
        self.layers_with_path.append(layer_id)

    def __eventSelectionChanged__(self, event: FlightEvent | None):
        """
        Handle a click on a flight event.
        Args:
            event (FlightEvent): The clicked flight event.
        """
        self.__lazy_load_objects()
        assert self.event_dock_widget is not None
        self.event_dock_widget.load_event(event)
        self.__highlight_event_on_map(event)

    def __set_current_layer(self, layer: QgsMapLayer | None):
        """
        Set the current layer to the given layer.
        """
        if layer is None:
            return
        self.__lazy_load_objects()
        assert self.gantt_chart is not None
        assert self.event_dock_widget is not None
        self.gantt_chart.set_current_id(layer.id())
        if not self.pathIsInitialized(layer.id()):
            self.event_dock_widget.hide()
            if self.path_editor is None:
                return
            self.path_editor.clear()
        self.gantt_chart.refresh(layer.name())
        self.event_dock_widget.refresh()
        self.__highlight_event_on_map(None)

    def __write_log_message__(self, messageLevel: Qgis.MessageLevel, error_message: str) -> None:
        """
        Write an error message to the QGIS message bar.
        """
        message_bar = self.iface.messageBar()
        assert message_bar, "Message bar must be initialized."
        message_bar.pushMessage(error_message, level=messageLevel)

    def __render_path(self):
        """
        Render a flight path on the map canvas.
        """
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        currentLayer = canvas.currentLayer()
        assert currentLayer, "Current layer must be initialized."

        self.__lazy_load_objects()
        assert self.gantt_chart is not None
        assert self.event_dock_widget is not None
        self.gantt_chart.render(currentLayer)
        self.gantt_chart.refresh(currentLayer.name())

    def __modify_path(self, path: FlightPath) -> None:
        """Add a new FlightPath to the Gantt chart.

        Note:
            This method is called when the user has finished drawing the first path.
        Args:
            path (FlightPath): The new FlightPath to add.
        """
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        current_layer = canvas.currentLayer()
        assert current_layer, "Current layer must be initialized."
        layer_id = current_layer.id()
        assert self.gantt_chart, "Gantt chart must be initialized."
        assert self.event_dock_widget, "Event dock widget must be initialized."
        self.gantt_chart.set_current_id(layer_id)
        if self.pathIsInitialized(layer_id):
            self.gantt_chart.modify_path(path)
        else:
            self.initializePath(layer_id)
            self.gantt_chart.add_path(path)
            canvas.window().addDockWidget(Qt.BottomDockWidgetArea, self.gantt_chart)
            canvas.window().addDockWidget(Qt.RightDockWidgetArea, self.event_dock_widget)
            self.event_dock_widget.show()

    def __remove_event(self, flight_event: FlightEvent) -> None:
        """Callback for when events are to be removed."""
        assert self.gantt_chart, "Gantt chart must be initialized."
        self.gantt_chart.remove_event(flight_event)
        self.__render_path()
        self.__eventSelectionChanged__(None)

    def __add_new_event(self, flight_event: FlightEvent) -> None:
        """
        Add a new FlightEvent to the chart, 
        setting the velocity of the event to the velocity of the first FlightPath.

        Args:
            flight_event (FlightEvent): The new FlightEvent to add.
        Asserts:
            self.pathIsInitialized(id): The first FlightPath must be created before adding events.
        """
        # Example logic to add a new event to the first FlightPath (customize as needed)
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        current_layer = canvas.currentLayer()
        assert current_layer, "Current layer must be initialized"
        assert self.gantt_chart, "Gantt chart must be initialized."

        self.gantt_chart.set_current_id(current_layer.id())
        layer_id = self.gantt_chart.currentId()
        assert self.pathIsInitialized(
            layer_id), "Current ID must be in first path created."
        self.gantt_chart.add_event(flight_event)
        self.__highlight_event_on_map(None)

    def __highlight_event_on_map(self, event: FlightEvent | None) -> None:
        """Highlight a segment on the map canvas when an event is hovered."""
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        if not event:
            # Clear highlight when mouse leaves event area
            self.highlight_band.hide()
            canvas.refresh()
            return

        assert self.gantt_chart, "Gantt chart must be initialized."
        # Define geometry based on event's position data
        path = self.gantt_chart.path()
        if event not in path or not event.isActive:
            self.__highlight_event_on_map(None)
            return
        self.highlight_band.reset()
        for e in path:
            if e is event:
                self.highlight_band.addGeometry(
                    QgsGeometry.fromPolyline(e.as_linestring().points()))
                break
        canvas.refresh()

    def canvasPressEvent(self, e: QgsMapMouseEvent):
        """
        Handle mouse press events.
        """
        if e.button() == Qt.LeftButton:
            canvas = self.iface.mapCanvas()
            assert canvas, "Canvas must be initialized."
            self.__lazy_load_objects()
            # Get the clicked position
            transformed_point = canvas.getCoordinateTransform()
            if transformed_point is None:
                return
            point = QgsPoint(transformed_point.toMapCoordinates(e.pos()))
            point.setZ(1000.0)
            # print(point, e.pos(), e.mapPoint())
            if self.path_editor is None:
                self.path_editor = FlightPathEditor(point)
                self.path_editor.path_changed.connect(self.__modify_path)
                self.path_editor.event_input_failed.connect(
                    self.__write_log_message__)
                canvas.window().addDockWidget(Qt.RightDockWidgetArea, self.path_editor)
            else:
                self.path_editor.setPoint(point)
