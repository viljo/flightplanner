import json
from FlightPath.PositionData import PositionData
from qgis.PyQt.QtCore import QObject, pyqtSignal
from qgis.core import QgsPoint
from qgis.utils import Qgis
from FlightPath import FlightPath
from FlightPath.FlightEvent import FlightEvent


class FlightPathHandler(QObject):
    """
    A class that handles the creation and management of FlightPath objects.

    The FlightPathHandler class provides methods for creating and managing FlightPath objects,
    which represent a series of points connected by lines. It also provides methods for
    adding and removing points from the FlightPath, as well as for saving and loading the
    FlightPath to and from a file.

    The FlightPathHandler class also provides a signal, `flight_event_saved`, which is emitted
    when a FlightPath is saved. This signal can be used by the main application to handle the
    saved FlightPath.
    """

    flight_event_saved = pyqtSignal(FlightEvent)
    flight_path_changed = pyqtSignal(FlightPath)
    time_range_changed = pyqtSignal(int)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)

    def __init__(self, parent: QObject = None):
        """Initialize the FlightPathHandler."""
        super().__init__(parent)
        self.flight_paths: dict[str, list[FlightPath]] = {}
        #self.event_input_failed = pyqtSignal(Qgis.MessageLevel, str)

    def add_path(self, path_id: str, path: FlightPath):
        """Add `path` to the current layer."""
        if path_id in self.flight_paths:
            self.flight_paths[path_id].append(path)
        else:
            self.flight_paths[path_id] = [path]

    def remove_path(self, path_id: str | None):
        """Remove the path with the given `path_id`."""
        if path_id is None:
            return
        if path_id in self.flight_paths:
            del self.flight_paths[path_id]

    def modify_path(self, path_id: str, path: FlightPath):
        """Modify the current path using parameters from `path`.

        Args:
            path (FlightPath): The new path to use.
        Note:
            Does not overwrite the current path. Instead, it modifies the current path using the parameters from `path`.
            This method emits the `flight_path_changed` signal.
        """
        current: FlightPath = self.flight_paths[path_id][0]
        current.initial_position = path.initial_position
        current.R = path.R
        current.initial_velocity = path.initial_velocity
        current.ptype = path.ptype

        self.flight_path_changed.emit(current)

    def remove_event(self, path_id: str, event: FlightEvent | None):
        """Remove `event` from the current path."""
        if event is None:
            return
        current: FlightPath = self.path(path_id)
        if event in current:
            current.remove_event(event)

    def modify_event(self,  path_id: str, current: FlightEvent, new: FlightEvent):
        """Modify `current` event with parameters from `new`.
        Args:
            path_id (str): The id of the path to add the event to.
            current (FlightEvent): The event to modify.
            new (FlightEvent): The new event to use.
        Note:
            Blindly overwrites the current event with the new event.
        """
        assert path_id in self.flight_paths

        try:
            for path in self.flight_paths[path_id]:
                if current in path:
                    path.modify_event(current, new)
                    break
        except (AssertionError, ValueError) as e:
            self.event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))

    def add_event(self, path_id: str, event: FlightEvent):
        """Add a new event to the current FlightPath.

        Args:
            path_id (str): The id of the path to add the event to.
            event (FlightEvent): The event to add.
        Note:
            Will not add event if the current id doess not exist.
        """
        if path_id in self.flight_paths:
            try:
                self.flight_paths[path_id][0].add_event(event)
            except (AssertionError, ValueError) as e:
                self.event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))

    def get_layer_id(self, path: FlightPath) -> str | None:
        """
        Get the layer id of the given `path`.

        Args:
            path (FlightPath): The path to get the layer id of.
        Returns:
            Optional[str]: The layer id of the given path.
        """
        for layer_id, paths in self.flight_paths.items():
            if path in paths:
                return layer_id
        return None

    def get_point_data(self, point: QgsPoint) -> tuple[FlightEvent | None, PositionData | None]:
        """
        Get the FlightEvent and PositionData for the given point.
        """
        for p in self.flight_paths.values():
            for event in p[0]:
                data = event.get_data_at_point(point)
                if data is not None:
                    return (event, data)
        return (None, None)

    def get_layers(self) -> list[str]:
        """Return a list of layer ids."""
        return list(self.flight_paths.keys())

    def __getitem__(self, layer_id) -> FlightPath:
        """Return a FlightPath based on `layer_id`."""
        return self.path(layer_id)

    def __iter__(self):
        """Return an iterator for the current layer id."""
        return iter(self.flight_paths)

    def __len__(self) -> int:
        """Return the ammount of FlightPaths."""
        return len(self.flight_paths)

    def __contains__(self, layer_id: str) -> bool:
        """Verify that the `id` id one of the cached layer ids."""
        return layer_id in self.flight_paths

    def path(self, layer_id: str) -> FlightPath:
        """
        Get the FlightPath object associated with the given layer_id.

        If no layer_id is provided, the current FlightPath is returned.
        Args:
            layer_id (str, optional): The layer_id of the FlightPath to get. Defaults to None.
        Returns:
            FlightPath: The FlightPath object associated with the given layer_id.
        Raises:
            KeyError: If the layer_id is not found.
        """
        return self.paths(layer_id)[0]

    def paths(self, layer_id: str) -> list[FlightPath]:
        """
        Get the all `FlightPath`s.

        If no layer_id is provided, the current FlightPath is returned.
        Args:
            layer_id (str, optional): The layer_id of the FlightPath to get. Defaults to None.
        Returns:
            FlightPath: The FlightPath object associated with the given layer_id.
        Raises:
            KeyError: If the layer_id is not found.
        """
        return self.flight_paths[layer_id]

    def to_json(self) -> str:
        """Serialize FlightPathHandler to JSON string"""
        return json.dumps(self.to_dict())

    def to_dict(self) -> dict:
        """Serialize FlightPathHandler to dict"""
        paths = {}
        for k, path in self.flight_paths.items():
            paths[k] = [v.to_dict() for v in path]

        return {
            'flight_paths': paths,
        }

    @classmethod
    def from_json(cls, json_str: str) -> 'FlightPathHandler':
        """Create FlightPathHandler from JSON string"""
        return FlightPathHandler.from_dict(json.loads(json_str))

    @classmethod
    def from_dict(cls, dct: dict) -> 'FlightPathHandler':
        """Create FlightPathHandler from dict"""
        if "flight_paths" not in dct:
            raise TypeError(
                "Dict cannot be deserialized into a FlightPathHandler")

        handler = FlightPathHandler()
        for layer_id, paths_data in dct["flight_paths"].items():
            handler.flight_paths[layer_id] = [
                FlightPath.from_dict(path_data) for path_data in paths_data
            ]
        return handler
