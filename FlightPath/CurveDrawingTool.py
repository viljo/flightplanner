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
from qgis.gui import QgsMapTool, QgisInterface, QgsMapMouseEvent, QgsRubberBand
from qgis.core import QgsPoint, Qgis, QgsMapLayer, QgsGeometry, QgsVectorLayer, QgsProject
from FlightPath import FlightPath, FlightEvent
from FlightPath.Widgets.FlightEventTimeline import FlightEventTimeline
from FlightPath.Widgets.FlightEventEditor import FlightEventEditor
from FlightPath.Widgets.FlightPathEditor import FlightPathEditor
from FlightPath.FlightPathHandler import FlightPathHandler
from FlightPath.Track import Track


class CurveDrawingTool(QgsMapTool):
    """Used to create flight paths."""

    def __init__(self, iface: QgisInterface, handler: FlightPathHandler | None = None, timeline: FlightEventTimeline | None = None):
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
        self.flight_manager = handler

        self.event_editor = None
        self.timeline = timeline
        self.highlight_band = QgsRubberBand(canvas)
        # Change to green for clicked highlight
        self.highlight_band.setColor(QColor("green"))
        self.highlight_band.setWidth(5)
        canvas.currentLayerChanged.connect(self.__set_current_layer)

    def __connect_signals(self):
        """Connect signals to event handlers."""

        assert self.timeline is not None, "Timeline must be initialized."
        assert self.flight_manager is not None, "Flight manager must be initialized."
        assert self.path_editor is not None, "Path editor must be initialized."
        assert self.event_editor is not None, "Event editor must be initialized."

        self.timeline.eventSelectionChanged.connect(
            self.__eventSelectionChanged__)
        self.event_editor.event_saved.connect(self.__add_new_event)

        self.event_editor.event_modified.connect(
            self.__modify_event)
        self.event_editor.event_removed.connect(self.__remove_event)

        self.timeline.log_message.connect(self.__write_log_message__)
        self.event_editor.event_input_failed.connect(
            self.__write_log_message__)
        self.timeline.eventAddEventBefore.connect(
            self.event_editor.prefill_event_time_before)
        self.timeline.eventAddEventAfter.connect(
            self.event_editor.prefill_event_time_after)

        self.path_editor.path_changed.connect(self.__modify_path)
        self.path_editor.event_input_failed.connect(
            self.__write_log_message__)

    def __lazy_load_objects(self, point: QgsPoint | None = None):
        """Connect signals to event handlers."""

        if self.event_editor is None:
            self.event_editor = FlightEventEditor()
        if self.timeline is None:
            self.timeline = FlightEventTimeline()
        if self.flight_manager is None:
            self.flight_manager = FlightPathHandler()
        if self.path_editor is None:
            self.path_editor = FlightPathEditor(point)

        self.__connect_signals()

    def __modify_event(self, event: FlightEvent):
        """Modify the selected event."""
        assert self.flight_manager, "Flight manager must be initialized."
        assert self.timeline, "Timeline must be initialized."
        assert self.timeline.current_event is not None, "No event selected."
        self.flight_manager.modify_event(self.timeline.current_event, event)
        self.__render_path()
        self.__eventSelectionChanged__(None)

    def __eventSelectionChanged__(self, event: FlightEvent | None):
        """
        Handle a click on a flight event.
        Args:
            event (FlightEvent): The clicked flight event.
        """
        assert self.event_editor is not None
        self.event_editor.load_event(event)
        self.__highlight_event_on_map(event)

    def __set_current_layer(self, layer: QgsMapLayer | None):
        """
        Set the current layer to the given layer.
        """
        if layer is None:
            # TODO: Hide everything?
            return
        self.__lazy_load_objects()
        assert self.timeline is not None
        assert self.event_editor is not None
        assert self.flight_manager, "Flight manager must be initialized."
        assert self.path_editor is not None
        self.flight_manager.set_current_id(layer.id())
        if layer.id() not in self.flight_manager:
            self.event_editor.hide()
            self.path_editor.clear()
            self.timeline.hide()
        else:
            self.__modify_path(self.flight_manager.path())
            self.path_editor.set_path(self.flight_manager.path())

        self.event_editor.refresh()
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

        assert self.timeline is not None
        assert self.event_editor is not None
        assert self.flight_manager, "Flight manager must be initialized."
        self.render(currentLayer)
        self.timeline.render(
            currentLayer.name(), self.flight_manager.paths(currentLayer.id()))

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
        assert self.flight_manager is not None, "Flight manager must be initialized."
        assert self.timeline is not None, "Timeline must be initialized."
        assert self.event_editor is not None, "Event editor must be initialized."
        self.flight_manager.set_current_id(layer_id)
        if layer_id in self.flight_manager:
            self.flight_manager.modify_path(path)
        else:
            self.flight_manager.add_path(path)
            self.__render_path()

        if not self.event_editor.isVisible():
            canvas.window().addDockWidget(Qt.RightDockWidgetArea, self.event_editor)
            self.event_editor.show()

        if not self.timeline.isVisible():
            canvas.window().addDockWidget(Qt.BottomDockWidgetArea, self.timeline)
            self.timeline.show()

    def __remove_event(self, flight_event: FlightEvent) -> None:
        """Callback for when events are to be removed."""
        assert self.flight_manager, "Gantt chart must be initialized."
        self.flight_manager.remove_event(flight_event)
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
        assert self.timeline, "Timeline must be initialized."
        assert self.flight_manager, "Flight manager must be initialized."

        self.flight_manager.set_current_id(current_layer.id())
        layer_id = self.flight_manager.currentId
        assert layer_id in self.flight_manager, "Current ID must be in first path created."
        self.flight_manager.add_event(flight_event)
        self.__highlight_event_on_map(None)
        self.__render_path()

    def __highlight_event_on_map(self, event: FlightEvent | None) -> None:
        """Highlight a segment on the map canvas when an event is hovered."""
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        if not event:
            # Clear highlight when mouse leaves event area
            self.highlight_band.hide()
            canvas.refresh()
            return

        # Define geometry based on event's position data
        assert self.flight_manager, "Flight manager must be initialized."
        path = self.flight_manager.path()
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

    def render(self, layer: QgsVectorLayer):
        """Render the flight path on the specified layer.

        Args:
            layer (QgsVectorLayer): The layer to render the flight path on.
        Note:
            The layer must have a 'FlightPath' connected to it via 'flight_manager'
        """
        if not layer.isValid():
            return

        assert self.flight_manager, "Timeline must be initialized."

        if layer.id() not in self.flight_manager:
            return

        track = Track(self.flight_manager.path(layer.id()))
        track.render(layer)

    def canvasPressEvent(self, e: QgsMapMouseEvent):
        """
        Handle mouse press events.
        """
        if e.button() == Qt.LeftButton:
            canvas = self.iface.mapCanvas()
            assert canvas, "Canvas must be initialized."
            # Get the clicked position
            transformed_point = canvas.getCoordinateTransform()
            if transformed_point is None:
                return
            point = QgsPoint(transformed_point.toMapCoordinates(e.pos()))
            point.setZ(1000.0)
            if self.path_editor is None:
                self.__lazy_load_objects(point)

                canvas.window().addDockWidget(Qt.RightDockWidgetArea, self.path_editor)
            else:
                self.path_editor.setPoint(point)

    def __load_paths_from_project(self) -> None:
        """Load paths from a QGIS project.
        """
        self.__write_log_message__(
            Qgis.MessageLevel.Info, "Loading paths from project...")

        project = QgsProject.instance()
        assert project, "Project must be initialized."
        data, success = project.readEntry("FlightPaths", "paths_data", "")
        if success and data:
            self.flight_manager = FlightPathHandler.from_json(data)

            pos = self.flight_manager.path().initial_position
            self.__lazy_load_objects(QgsPoint(pos[0, 0], pos[1, 0], pos[2, 0]))

            assert self.path_editor, "Path editor must be initialized."
            self.path_editor.set_path(self.flight_manager.path())

            canvas = self.canvas()
            assert canvas, "Canvas must be initialized."
            canvas.setLayers(project.mapLayers().values())
            canvas.setCurrentLayer(
                project.mapLayer(self.flight_manager.currentId))
            canvas.window().addDockWidget(Qt.RightDockWidgetArea, self.path_editor)
            canvas.window().addDockWidget(Qt.RightDockWidgetArea, self.event_editor)
            canvas.window().addDockWidget(Qt.BottomDockWidgetArea, self.timeline)

        else:
            self.__write_log_message__(
                Qgis.MessageLevel.Warning, "No paths found in project.")

    def __save_paths_from_project(self) -> None:
        """Save flight paths to current QGIS project"""
        project = QgsProject.instance()
        self.__write_log_message__(
            Qgis.MessageLevel.Info, "Saving paths to project...")
        assert project, "Project must be initialized."
        # Serialize flight manager data to JSON or similar format
        assert self.flight_manager is not None, "Flight manager must be initialized."
        serialized_data = self.flight_manager.to_json()
        # Store in project custom properties
        if project.writeEntry("FlightPaths", "paths_data", serialized_data):
            self.__write_log_message__(
                Qgis.MessageLevel.Info, f"Paths saved to project.")
        else:
            self.__write_log_message__(
                Qgis.MessageLevel.Warning, "Failed to save paths to project.")
