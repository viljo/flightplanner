import json
from qgis.PyQt.QtCore import QObject, pyqtSignal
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

    def __init__(self, parent: QObject = None):
        """Initialize the FlightPathHandler."""
        super().__init__(parent)
        self.flight_paths: dict[str, list[FlightPath]] = {}
        self.currentId: str = ""

    def add_path(self, path: FlightPath):
        """Add `path` to the current layer."""
        if self.currentId in self.flight_paths:
            self.flight_paths[self.currentId].append(path)
        else:
            self.flight_paths[self.currentId] = [path]

    def modify_path(self, path: FlightPath):
        """Modify the current path using parameters from `path`.

        Args:
            path (FlightPath): The new path to use.
        Note:
            Does not overwrite the current path. Instead, it modifies the current path using the parameters from `path`.
            This method emits the `flight_path_changed` signal.
        """
        current: FlightPath = self.flight_paths[self.currentId][0]
        current.initial_position = path.initial_position
        current.R = path.R
        current.initial_velocity = path.initial_velocity
        current.ptype = path.ptype

        self.flight_path_changed.emit(current)

    def remove_event(self, event: FlightEvent | None):
        """Remove `event` from the current path."""
        if event is None:
            return
        current: FlightPath = self.path()
        if event in current:
            current.remove_event(event)

    def modify_event(self, current: FlightEvent, new: FlightEvent):
        """Modify `current` event with parameters from `new`.
        Args
        current (FlightEvent): The event to modify.
        new (FlightEvent): The new event to use.
        Note:
            Blindly overwrites the current event with the new event.
        """
        assert self.currentId in self.flight_paths

        for path in self.flight_paths[self.currentId]:
            if current in path:
                path.modify_event(current, new)
                break

    def add_event(self, event: FlightEvent):
        """Add a new event to the current FlightPath.

        Args:
            event (FlightEvent): The event to add.
        Note:
            Will not add event if the current id doess not exist.
        """
        if self.currentId in self.flight_paths:
            self.flight_paths[self.currentId][0].add_event(event)

    def set_current_id(self, layer_id: str) -> bool:
        """Set the current FlightPath to the one with the given layer_id.

        Args:
            layer_id (str): The layer_id of the FlightPath to set as the current one.
        Returns:
            bool: True if the current FlightPath was successfully set,
            False otherwise.
        Emits:
            `flight_path_changed` if `layer_id` is an existing path layer_id
        """
        if len(layer_id) == 0:
            return False

        if layer_id == self.currentId:
            return False

        self.currentId = layer_id

        return True

    def get_layer_id(self, path: FlightPath) -> str | None:
        """Get the layer id of the given `path`."""
        for layer_id, paths in self.flight_paths.items():
            if path in paths:
                return layer_id
        return None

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

    def path(self, layer_id: str | None = None) -> FlightPath:
        """
        Get the FlightPath object associated with the given layer_id.

        If no layer_id is provided, the current FlightPath is returned.
        Args:
            layer_id (str, optional): The layer_id of the FlightPath to get. Defaults to None.
        Returns:
            FlightPath: The FlightPath object associated with the given layer_id.
        """
        return self.paths(layer_id)[0]

    def paths(self, layer_id: str | None = None) -> list[FlightPath]:
        """
        Get the all `FlightPath`s.

        If no layer_id is provided, the current FlightPath is returned.
        Args:
            layer_id (str, optional): The layer_id of the FlightPath to get. Defaults to None.
        Returns:
            FlightPath: The FlightPath object associated with the given layer_id.
        """
        if layer_id is None:
            layer_id = self.currentId
        return self.flight_paths[layer_id]

    def path_id(self, path: FlightPath) -> str | None:
        """Get the layer_id of the given `path`."""
        for k, v in self.flight_paths.items():
            if path in v:
                return k
        return None

    def to_json(self) -> str:
        """Serialize FlightPathHandler to JSON string"""
        return json.dumps(self.to_dict())

    def to_dict(self) -> dict:
        """Serialize FlightPathHandler to dict"""
        paths = {}
        for k, path in self.flight_paths.items():
            paths[k] = [v.to_dict() for v in path]

        return {
            'current_id': self.currentId,
            'flight_paths': paths,
        }

    @classmethod
    def from_json(cls, json_str: str) -> 'FlightPathHandler':
        """Create FlightPathHandler from JSON string"""
        return FlightPathHandler.from_dict(json.loads(json_str))

    @classmethod
    def from_dict(cls, dct: dict) -> 'FlightPathHandler':
        """Create FlightPathHandler from dict"""
        if not all(key in dct for key in ("flight_paths", "current_id")):
            raise TypeError(
                "Dict cannot be deserialized into a FlightPathHandler")

        handler = FlightPathHandler()
        for layer_id, paths_data in dct["flight_paths"].items():
            handler.flight_paths[layer_id] = [
                FlightPath.from_dict(path_data) for path_data in paths_data
            ]
        handler.currentId = dct["current_id"]
        return handler
