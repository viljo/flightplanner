import numpy as np
from qgis.core import QgsCoordinateReferenceSystem, QgsPoint


class Position:
    """
    A class representing a position in 3D space.

    Attributes:
        x (float): The x-coordinate of the position.
        y (float): The y-coordinate of the position.
        z (float): The z-coordinate of the position.
    """

    def __init__(self, x: float, y: float, z: float, crs: QgsCoordinateReferenceSystem = QgsCoordinateReferenceSystem.fromOgcWmsCrs("EPSG:4326")):
        """
        Initializes a new instance of the Position class.
        Uses WGS 84 as standard coordinate system.
        Args:
            x (float): The x-coordinate of the position.
            y (float): The y-coordinate of the position.
            z (float): The z-coordinate of the position.
        """
        self.x = x
        self.y = y
        self.z = z
        self.crs = crs

    def __str__(self):
        """
        Returns a string representation of the Position object.
        Returns:
            str: A string representation of the Position object.
        """
        return f"Position(x={self.x}, y={self.y}, z={self.z}, crs={self.crs.authid()})"

    def to_dict(self):
        """
        Returns a JSON representation of the Position object.
        Returns:
            dict: A dictionary containing the x, y and z coordinates, and the CRS of the position.
        """
        return {
            "x": self.x,
            "y": self.y,
            "z": self.z,
            "crs": self.crs.authid()
        }

    def to_qgis_point(self) -> QgsPoint:
        """
        Returns a QGIS point representation of the Position object.
        Returns:
            QgsPoint: A QGIS point representing the position.
        """
        return QgsPoint(self.x, self.y, self.z)

    def to_ndarray(self) -> np.ndarray:
        """
        Returns a NumPy array representation of the Position object.
        Returns:
            np.ndarray: A NumPy array representing the position.
        """
        return np.array([[self.x], [self.y], [self.z]])

    @classmethod
    def from_dict(cls, json_data: dict) -> 'Position':
        """
        Creates a Position object from a JSON dictionary.
        Args:
            json_data (dict): A dictionary containing the x, y, and z coordinates of the position.
        Returns:
            Position: A Position object representing the position specified in the JSON dictionary.
        """
        crs = QgsCoordinateReferenceSystem(
            json_data["crs"]) if "crs" in json_data else QgsCoordinateReferenceSystem.fromOgcWmsCrs("EPSG:4326")
        return Position(float(json_data["x"]), float(json_data["y"]), float(json_data["z"]), crs)

    @classmethod
    def from_qgis_point(cls, point: QgsPoint, crs: QgsCoordinateReferenceSystem | None = QgsCoordinateReferenceSystem.fromOgcWmsCrs("EPSG:4326")) -> 'Position':
        """
        Creates a Position object from a QGIS point.
        Args:
            point (QgsPointXY): A QGIS point representing the position.
        Returns:
            Position: A Position object representing the position specified in the QGIS point.
        """
        z = point.z() if point.is3D() else 0.0
        return Position(point.x(), point.y(), z, crs)

    @classmethod
    def from_ndarray(cls, array: np.ndarray) -> 'Position':
        """
        Creates a Position object from a NumPy array.
        Args:
            array (np.ndarray): A NumPy array representing the position.
        Returns:
            Position: A Position object representing the position specified in the NumPy array.
        """
        assert array.shape == (3, 1)
        return Position(
            x=float(array[0][0]),
            y=float(array[1][0]),
            z=float(array[2][0])
        )

    def __eq__(self, other: object) -> bool:
        """
        Checks if two Position objects are equal.
        Args:
            other (Position): The other Position object to compare to.
        Returns:
            bool: True if the two Position objects are equal, False otherwise.
        """
        if not isinstance(other, Position):
            return False
        return self.x == other.x and self.y == other.y and self.z == other.z
