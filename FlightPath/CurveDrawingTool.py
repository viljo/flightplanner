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
import json
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor
from qgis.gui import QgsMapTool, QgisInterface, QgsMapMouseEvent, QgsRubberBand, QgsMapCanvas
from qgis.core import QgsPoint, Qgis, QgsMapLayer, QgsGeometry, QgsVectorLayer, QgsProject
from FlightPath import FlightPath, FlightEvent
from FlightPath.Widgets.FlightEventTimeline import FlightEventTimeline
from FlightPath.Widgets.FlightEventEditor import FlightEventEditor
from FlightPath.Widgets.FlightPathEditor import FlightPathEditor
from FlightPath.FlightPathHandler import FlightPathHandler
from FlightPath.FlightRelationManager import FlightRelationManager
from FlightPath.Track import Track
from FlightPath.Widgets.FlightPathEditor import LayerID
from FlightPath.FlightRelation import FlightRelation
from FlightPath.Widgets.CoordinateDataPanel import CoordinateDataPanel
from FlightPath.Widgets.CoordinateShortcutPanel import CoordinateShortcutPanel
from FlightPath.Widgets.Dialogs.CoordinateShortcutsDialog import CoordinateShortcut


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
        instance = QgsProject.instance()
        assert instance, "Project must be initialized."
        instance.projectSaved.connect(self.__save_paths_from_project)
        instance.readProject.connect(self.__load_paths_from_project)
        instance.readProject.connect(self.__load_shortcuts_from_project)
        instance.layerWillBeRemoved.connect(self.__remove_layer)
        instance.cleared.connect(self.unload)
        self.path_relations = FlightRelationManager()
        self.coordinatePanel = None
        self.coordinateShortcuts = None

    def set_coordinate_shortcuts(self, shortcuts: list[CoordinateShortcut]):
        """Set the coordinate shortcuts for the tool.

        Args:
            shortcuts (list[CoordinateShortcut]): The list of coordinate shortcuts.
        """
        if self.coordinateShortcuts is not None:
            self.coordinateShortcuts.set_shortcuts(shortcuts)

    def __connect_signals(self):
        """Connect signals to event handlers."""

        assert self.timeline is not None, "Timeline must be initialized."
        assert self.flight_manager is not None, "Flight manager must be initialized."
        assert self.path_editor is not None, "Path editor must be initialized."
        assert self.event_editor is not None, "Event editor must be initialized."
        assert self.coordinatePanel is not None, "Coordinate panel must be initialized."
        assert self.coordinateShortcuts is not None, "Coordinate shortcuts panel must be initialized."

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
        self.path_editor.path_input_failed.connect(
            self.__write_log_message__)
        self.path_editor.relation_input_failed.connect(
            self.__write_log_message__)

        self.path_editor.relatedPathChanged.connect(self.__onRelationChanged)

        self.flight_manager.flight_path_changed.connect(
            self.__render_path)
        self.flight_manager.event_input_failed.connect(
            self.__write_log_message__)

        self.coordinateShortcuts.shortcutSelectionChanged.connect(
            lambda point: self.iface.mapCanvas().setCenter(point)  # type: ignore
        )
        self.coordinateShortcuts.shortcutsChanged.connect(
            self.__save_shortcuts
        )
        self.coordinateShortcuts.shortcut_input_failed.connect(
            self.__write_log_message__
        )

    def __onRelationChanged(self, relation: FlightRelation):
        """
        Handle the event when the relation between two paths is changed.
        Args:
            relation (FlightRelation): The relation between two paths.
        """
        canvas = self.canvas()
        assert canvas, "Canvas must be initialized."
        assert self.flight_manager, "Flight manager must be initialized."
        id = get_layer_id_from_name(canvas, relation.id)
        if id is None:
            return
        relation.id = canvas.currentLayer().id()  # type: ignore
        self.path_relations.add_relation(id, new_relation=relation)

    def __lazy_load_objects(self, point: QgsPoint | None = None):
        """Connect signals to event handlers."""

        if self.flight_manager is None:
            self.flight_manager = FlightPathHandler()

        canvas = self.canvas()
        assert canvas, "Canvas must be initialized."
        window = canvas.window()
        assert window, "Window must be initialized."

        if self.path_editor is None:
            self.path_editor = FlightPathEditor(point)
            window.addDockWidget(Qt.RightDockWidgetArea, self.path_editor)

        if self.event_editor is None:
            self.event_editor = FlightEventEditor()
            window.addDockWidget(Qt.RightDockWidgetArea, self.event_editor)
            self.event_editor.hide()

        if self.timeline is None:
            self.timeline = FlightEventTimeline()
            window.addDockWidget(Qt.BottomDockWidgetArea, self.timeline)
            self.timeline.hide()

        if self.coordinatePanel is None:
            crs = canvas.currentLayer().crs() if canvas.currentLayer() else None    # type: ignore
            if crs is None:
                instance = QgsProject.instance()
                assert instance is not None, "Project must be initialized."
                crs = instance.crs()
            self.coordinatePanel = CoordinateDataPanel(crs)
            window.addDockWidget(Qt.RightDockWidgetArea, self.coordinatePanel)

        if self.coordinateShortcuts is None:
            self.coordinateShortcuts = CoordinateShortcutPanel()
            window.addDockWidget(Qt.RightDockWidgetArea,
                                 self.coordinateShortcuts)

        self.__connect_signals()

    def __modify_event(self, event: FlightEvent):
        """Modify the selected event."""
        assert self.flight_manager, "Flight manager must be initialized."
        assert self.timeline, "Timeline must be initialized."
        assert self.timeline.current_event is not None, "No event selected."
        layer_id = self.canvas().currentLayer().id()    # type: ignore
        self.flight_manager.modify_event(
            layer_id,
            self.timeline.current_event,
            event
        )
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

    def __remove_layer(self, layer_id: str):
        """
        Remove the layer with the given layer ID.
        Args:
            layer_id (str): The ID of the layer to remove.
        """
        if self.flight_manager is not None:
            self.flight_manager.remove_path(layer_id)
        if self.path_relations is not None:
            self.path_relations.remove_relation(layer_id)

    def unload(self):
        if self.timeline is not None:
            self.timeline.hide()
        if self.event_editor is not None:
            self.event_editor.hide()
        if self.path_editor is not None:
            self.path_editor.hide()
        if self.coordinatePanel is not None:
            self.coordinatePanel.hide()

        if self.coordinateShortcuts is not None:
            self.coordinateShortcuts.hide()

        self.coordinatePanel = None
        self.timeline = None
        self.event_editor = None
        self.path_editor = None
        self.flight_manager = None
        self.coordinateShortcuts = None

    def __set_current_layer(self, layer: QgsMapLayer | None):
        """
        Set the current layer to the given layer.
        """
        if layer is None:
            # TODO: Hide everything?
            self.unload()
            return
        self.__lazy_load_objects()
        assert self.timeline is not None, "Timeline must be initialized."
        assert self.event_editor is not None, "Event editor must be initialized."
        assert self.flight_manager is not None, "Flight manager must be initialized."
        assert self.path_editor is not None,  "Path editor must be initialized."
        assert self.coordinatePanel is not None, "Coordinate panel must be initialized."
        assert self.coordinateShortcuts is not None, "Shortcut panel must be initialized."
        layer_id = layer.id()
        layers = self.flight_manager.get_layers()
        if layer_id in layers:
            layer.setCustomProperty("skipMemoryLayersCheck", 1)
            layers.remove(layer_id)

        self.path_editor.set_availiable_layer_names(
            [LayerID(*layer) for layer in zip(
                layers,
                get_layer_names_from_ids(
                    self.canvas(),
                    layers
                )
            )]
        )

        self.coordinatePanel.set_crs(layer.crs())

        if layer_id not in self.flight_manager:
            self.event_editor.hide()
            self.path_editor.clear(True)
            self.timeline.hide()
            self.timeline.clear(layer.name())
            return

        self.timeline.render(
            layer.name(),
            self.flight_manager.paths(layer_id),
        )
        self.event_editor.refresh()
        self.__highlight_event_on_map(None)
        self.path_editor.set_path(
            self.flight_manager.path(layer_id),
            self.path_relations.get_relation(layer_id),
            get_layer_name_from_id(
                self.canvas(),
                self.path_relations.get_parent(layer_id)
            )
        )
        self.timeline.show()
        self.event_editor.show()
        self.coordinateShortcuts.show()

    def __write_log_message__(self, messageLevel: Qgis.MessageLevel, error_message: str, duration: int = 5) -> None:
        """
        Write an error message to the QGIS message bar.
        """
        message_bar = self.iface.messageBar()
        assert message_bar, "Message bar must be initialized."
        message_bar.pushMessage(
            error_message,
            level=messageLevel,
            duration=duration
        )

    def __render_path(self, path: FlightPath | None = None):
        """
        Render a flight path on the map canvas.
        Args:
            Optional[path] (FlightPath): The flight path to render.
        """
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        if path is None:
            path = self.flight_manager.path(  # type: ignore
                canvas.currentLayer().id())    # type: ignore

        layer_id = self.flight_manager.get_layer_id(path)  # type: ignore

        path_layer = get_layer_from_id(canvas, layer_id)

        assert path_layer, "Current layer must be initialized."
        assert self.timeline is not None
        assert self.event_editor is not None
        assert self.flight_manager, "Flight manager must be initialized."
        self.render(path_layer)
        self.timeline.render(
            path_layer.name(),
            self.flight_manager.paths(
                path_layer.id()
            )
        )

    def __modify_path(self, path: FlightPath) -> None:
        """Add a new FlightPath to the Gantt chart.

        Note:
            This method is called when the user has finished modifying a path.
        Args:
            path (FlightPath): A modified or a new FlightPath to add.
        """

        def modify_child(parent_path: FlightPath, relation: FlightRelation):
            """
            Modify a path using  a relation.

            Args:
                path (FlightPath): The `FlightPath` to modify.
                relation (FlightRelation): The relation used to modify the `path`.
            Note:
                Will modify the `path` in the `flight_manager`.
            """
            child_path = parent_path.get_flight_path_from_relation(relation)
            child_id = relation.id
            assert self.flight_manager is not None, "Flight manager must be initialized."
            if child_path == self.flight_manager.path(child_id):
                return

            related_layer = get_layer_from_id(canvas, child_id)
            if not related_layer:
                return

            self.flight_manager.modify_path(
                related_layer.id(), child_path)
            modify_descendants(child_id, child_path)

        def modify_descendants(parent_id: str, parent_path: FlightPath):
            """
            Recursively modify all descendants of a path.

            Args:
                parent_id (str): The ID of the parent layer.
                parent_path (FlightPath): The parent path that was modified.
            """
            # Get all direct children of this parent
            children = self.path_relations.get_children(parent_id)

            # Process each child
            for relation in children:
                # Calculate the modified child path based on the relation
                modify_child(parent_path, relation)

        def is_path_changed(layer_id: str, path: FlightPath) -> bool:
            return path != self.flight_manager.path(layer_id)  # type: ignore

        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        current_layer = canvas.currentLayer()
        assert current_layer, "Current layer must be initialized."
        layer_id = current_layer.id()
        assert self.flight_manager is not None, "Flight manager must be initialized."
        assert self.timeline is not None, "Timeline must be initialized."
        assert self.event_editor is not None, "Event editor must be initialized."
        parent_id = self.path_relations.get_parent(layer_id)
        if layer_id in self.flight_manager:
            if not parent_id:
                if is_path_changed(layer_id, path):
                    self.flight_manager.modify_path(layer_id, path)

                    # if path has children, modify them as well
                    modify_descendants(layer_id, path)

            else:
                # current path is a child of another path
                relation = self.path_relations[layer_id]
                assert relation is not None
                related_path = self.flight_manager.path(
                    parent_id).get_flight_path_from_relation(relation)
                related_path.ptype = path.ptype
                self.flight_manager.modify_path(relation.id, related_path)

        else:
            self.flight_manager.add_path(layer_id, path)
            self.__render_path()

        self.timeline.render(
            current_layer.name(),
            self.flight_manager.paths(
                layer_id
            )
        )
        self.path_editor.set_path(  # type: ignore
            self.flight_manager.path(layer_id),
            self.path_relations[layer_id],
            get_layer_name_from_id(canvas, parent_id)
        )

        self.event_editor.show()
        self.timeline.show()

    def __remove_event(self, flight_event: FlightEvent) -> None:
        """Callback for when events are to be removed."""
        assert self.flight_manager, "Gantt chart must be initialized."
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        current_layer = canvas.currentLayer()
        assert current_layer, "Current layer must be initialized"
        self.flight_manager.remove_event(current_layer.id(), flight_event)
        self.__render_path()
        self.__eventSelectionChanged__(None)

    def __add_new_event(self, flight_event: FlightEvent) -> None:
        """
        Add a new FlightEvent to the chart,
        setting the velocity of the event to the velocity of the first FlightPath.

        Args:
            flight_event (FlightEvent): The new FlightEvent to add.
        Asserts:
            - The canvas must be initialized.
            - The current layer must be initialized.
            - The flight manager must be initialized.
            - The current ID must be in the first path created.
        """
        # Example logic to add a new event to the first FlightPath (customize as needed)
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        current_layer = canvas.currentLayer()
        assert current_layer, "Current layer must be initialized"
        assert self.flight_manager, "Flight manager must be initialized."

        self.flight_manager.add_event(current_layer.id(), flight_event)
        self.__highlight_event_on_map(None)
        self.__render_path()

    def __highlight_event_on_map(self, event: FlightEvent | None) -> None:
        """Highlight a segment on the map canvas when an event is hovered."""
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        self.highlight_band.reset()
        if not event:
            # Clear highlight when mouse leaves event area
            self.highlight_band.hide()
            self.highlight_band.reset()
            canvas.refresh()
            return

        # Define geometry based on event's position data
        assert self.flight_manager, "Flight manager must be initialized."

        self.highlight_band.addGeometry(
            QgsGeometry.fromPolyline(event.as_linestring().points()))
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
            point = self.__get_map_coordinate(e)
            if self.path_editor is None:
                self.__lazy_load_objects(point)
            else:
                currentLayer = canvas.currentLayer()
                assert currentLayer, "Current layer must be initialized."
                if not self.path_relations.has_parent(currentLayer.id()):
                    self.path_editor.set_point(point)

    def __get_map_coordinate(self, e: QgsMapMouseEvent) -> QgsPoint:
        """
        Get the point clicked on the map.
        """
        canvas = self.iface.mapCanvas()
        assert canvas, "Canvas must be initialized."
        transformed_point = canvas.getCoordinateTransform()
        if transformed_point is None:
            return QgsPoint()
        return QgsPoint(transformed_point.toMapCoordinates(e.pos()))

    def __save_shortcuts(self, shortcuts: list[CoordinateShortcut]):
        project = QgsProject.instance()
        assert project, "We need a prject to save data to"
        shortcuts_json = json.dumps([s.to_dict() for s in shortcuts])
        if not project.writeEntry(f"FlightPaths", "shortcuts", shortcuts_json):
            self.__write_log_message__(
                Qgis.MessageLevel.Warning,
                f"Failed to save shortcuts to project."
            )
            return

        self.__write_log_message__(
            Qgis.MessageLevel.Info,
            f"Saved shortcuts to project.",
            1
        )

    def __load_shortcuts_from_project(self):
        self.set_coordinate_shortcuts(self.get_shortcuts_from_project())

    def get_shortcuts_from_project(self) -> list[CoordinateShortcut]:
        """Get a list of coordinate shortcuts.

        Returns:
            list[CoordinateShortcut]: The list of coordinate shortcuts.
        """
        project = QgsProject.instance()
        assert project, "Cant read this project"

        shortcuts_json, success = project.readEntry(
            "FlightPaths", "shortcuts", "[]")
        if not success:
            self.__write_log_message__(
                Qgis.MessageLevel.Info,
                "Could not find any shortcuts"
            )
            return []

        try:
            shortcuts_list = json.loads(shortcuts_json)
            # Convert each dict to a CoordinateShortcut instance
            shortcuts = [CoordinateShortcut.from_dict(
                sc) for sc in shortcuts_list]
        except Exception as e:
            self.__write_log_message__(
                Qgis.MessageLevel.Warning,
                f"Failed to parse shortcuts: {e}"
            )
            return []

        return shortcuts

    def canvasMoveEvent(self, e: QgsMapMouseEvent):
        """
        Handle mouse move events.
        """
        if self.flight_manager is None:
            return
        if self.coordinatePanel is None:
            return
        if self.timeline is None:
            return

        point = self.__get_map_coordinate(e)
        ev, point_data = self.flight_manager.get_point_data(point)
        self.timeline.select_event(ev)
        self.coordinatePanel.set_input(point_data)

    def __load_paths_from_project(self) -> None:
        """Load paths from a QGIS project.
        """
        project = QgsProject.instance()
        assert project, "Project must be initialized."

        path_data, success = project.readEntry("FlightPaths", "paths_data", "")
        if not success:
            self.__write_log_message__(
                Qgis.MessageLevel.Warning, "Failed to load paths from project.")
            return

        flight_relations, success = project.readEntry(
            "FlightPaths", "flight_relations", "")
        if not success:
            self.__write_log_message__(
                Qgis.MessageLevel.Warning, "Failed to load relations from project.")
            return
        self.path_relations = FlightRelationManager.from_json(
            flight_relations)

        self.flight_manager = FlightPathHandler.from_json(path_data)

        self.__lazy_load_objects(None)

        canvas = self.canvas()
        assert canvas, "Canvas must be initialized."
        canvas.setMapTool(self)
        for l in project.mapLayers().values():
            l.setCustomProperty("skipMemoryLayersCheck", 1)
        canvas.setLayers(project.mapLayers().values())

        for path in self.flight_manager.get_layers():
            self.__render_path(self.flight_manager.path(path))

        canvas.setCurrentLayer(
            get_layer_from_id(
                canvas, self.flight_manager.get_layers()[0]
            )
        )
        self.timeline.show()
        self.event_editor.show()
        self.coordinatePanel.show()
        self.coordinateShortcuts.show()

    def __save_paths_from_project(self) -> None:
        """Save flight paths to current QGIS project"""
        project = QgsProject.instance()
        assert project, "Project must be initialized."
        assert self.flight_manager, f"Flight manager must be initialized."

        if not project.writeEntry("FlightPaths", "paths_data", self.flight_manager.to_json()):
            self.__write_log_message__(
                Qgis.MessageLevel.Warning, f"Failed to save paths to project.")
            return

        if not project.writeEntry("FlightPaths", "flight_relations", self.path_relations.to_json()):
            self.__write_log_message__(
                Qgis.MessageLevel.Warning, f"Failed to save flight relations to project.")
            return

        self.__write_log_message__(
            Qgis.MessageLevel.Info, f"Saved paths to project.", 1)


def get_layer_names_from_ids(canvas: QgsMapCanvas, layer_ids: list[str]) -> list[str]:
    """Get layer names from layer ids.

    Args:
        layer_ids (list[str]): The layer ids to get names from.

    Returns:
        list[str]: The layer names.
    """
    return [get_layer_name_from_id(canvas, id) for id in layer_ids]  # type: ignore # nopep8


def get_layer_from_id(canvas: QgsMapCanvas, layer_id: str | None) -> QgsMapLayer | None:
    """Get layer names from layer ids.

    Args:
        layer_ids (list[str]): The layer ids to get names from.

    Returns:
        list[str]: The layer names.
    """
    if layer_id is None:
        return None
    layers = canvas.layers()
    ret = None
    for layer in layers:
        if layer.id() == layer_id:
            ret = layer
            break
    return ret


def get_layer_id_from_name(canvas: QgsMapCanvas, layer_name: str) -> str | None:
    """Get layer id from layer name.
    Args:
        layer_name (str): The layer name to get id from.
    Returns:
         str: The layer id.
    """
    layers = canvas.layers()
    for layer in layers:
        if layer.name() == layer_name:
            return layer.id()
    return None


def get_layer_name_from_id(canvas: QgsMapCanvas, layer_id: str | None) -> str | None:
    """Get layer name from layer id.
    Args:
        layer_id (str): The layer id to get name from.
    Returns:
         str: The layer name.
    """
    if layer_id is None:
        return None
    layers = canvas.layers()
    for layer in layers:
        if layer.id() == layer_id:
            return layer.name()
    return None
