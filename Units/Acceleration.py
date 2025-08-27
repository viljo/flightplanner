from enum import IntEnum
import math
import numpy as np


class Acceleration():
    """Wraps common acceleration units and provides conversion methods."""

    MS2_TO_FTS2_FACTOR = 0.3048

    class Unit(IntEnum):
        """Unit of acceleration."""
        MS2 = 0
        FS2 = 1

        def __str__(self):
            match (self):
                case self.MS2: return "m/s\u00B2"
                case self.FS2: return "ft/s\u00B2"

    def __init__(self, acceleration: float, atype: Unit = Unit.MS2):
        """
        Initializes an `Acceleration` object with the given acceleration.

        Args:
            acceleration (float): The acceleration of the object.
        """
        self.unit = atype
        self.value = acceleration

    def as_meters_per_second_squared(self) -> float:
        """
        Return the acceleration in meters per second squared.
        """
        if self.unit == Acceleration.Unit.MS2:
            return self.value
        return self.value * self.MS2_TO_FTS2_FACTOR

    def as_feet_per_second_squared(self) -> float:
        """
        Return the acceleration in feet per second squared.
        """
        if self.unit == Acceleration.Unit.FS2:
            return self.value
        return self.value / self.MS2_TO_FTS2_FACTOR

    def as_vector(self) -> np.ndarray:
        """
        Return the acceleration as a 3D vector in meters per second squared.
        """
        return np.array([[self.as_meters_per_second_squared()], [0], [0]])

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Acceleration):
            return math.isclose(self.as_meters_per_second_squared(), other.as_meters_per_second_squared())
        if isinstance(other, (int, float)):
            return math.isclose(self.as_meters_per_second_squared(), other)
        return False
