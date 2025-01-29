from enum import IntEnum
import math
import numpy as np

class Acceleration():
    """Wraps common acceleration units and provides conversion methods."""

    class Type(IntEnum):
        """Unit of acceleration."""
        MS2 = 0
        FTS = 1


    def __init__(self, acceleration: float, atype: Type=Type.MS2):
        """
        Initializes an `Acceleration` object with the given acceleration.

        Args:
            acceleration (float): The acceleration of the object.
        """
        self.atype = atype
        self.acceleration = acceleration

    def as_meters_per_second_squared(self) -> float:
        """
        Return the acceleration in meters per second squared.
        """
        if self.atype == Acceleration.Type.MS2:
            return self.acceleration
        return self.acceleration * 0.3048

    def as_feet_per_second_squared(self) -> float:
        """
        Return the acceleration in feet per second squared.
        """
        if self.atype == Acceleration.Type.FTS:
            return self.acceleration
        return self.acceleration / 0.3048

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
