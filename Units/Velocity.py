from enum import IntEnum
import math
from typing import Callable
import numpy as np


class Velocity():
    """Wraps common velocity units and provides conversion methods."""

    class Type(IntEnum):
        """Unit of velocity."""
        MS = 0
        FS = 1
        KMH = 2
        KNOTS = 3
        MPH = 4
        MACH = 5

        def __str__(self):
            match (self):
                case self.MS: return "m/s"
                case self.FS: return "f/s"
                case self.KMH: return "kmh"
                case self.KNOTS: return "kn"
                case self.MPH: return "mph"
                case self.MACH: return "mach"

    MS_TO_FS = 0.3048
    MS_TO_KMH = 0.277778
    MS_TO_KNOTS = 0.514444
    MS_TO_MPH = 0.44704
    MS_TO_MACH = 343.0

    def __init__(self, velocity: float, vtype: Type = Type.MS):
        """
        Initializes a `Velocity` object with the given velocity.
        Args:
            velocity (float): The velocity of the object.
            vtype (Type): The type of the velocity unit.
        """

        self.vtype = vtype
        self.velocity = velocity

    def as_meters_per_second(self) -> float:
        """
        Return the velocity in meters per second.
        """
        if self.vtype == Velocity.Type.MS:
            return self.velocity
        if self.vtype == Velocity.Type.FS:
            return self.velocity * self.MS_TO_FS
        if self.vtype == Velocity.Type.KMH:
            return self.velocity * self.MS_TO_KMH
        if self.vtype == Velocity.Type.KNOTS:
            return self.velocity * self.MS_TO_KNOTS
        if self.vtype == Velocity.Type.MPH:
            return self.velocity * self.MS_TO_MPH
        if self.vtype == Velocity.Type.MACH:
            return self.velocity * self.MS_TO_MACH
        return self.velocity

    def as_feet_per_second(self) -> float:
        """
        Return the velocity in feet per second.
        """
        return self.as_meters_per_second() / self.MS_TO_FS

    def as_kilometers_per_hour(self) -> float:
        """
        Return the velocity in kilometers per hour.
        """
        return self.as_meters_per_second() / self.MS_TO_KMH

    def as_knots(self) -> float:
        """
        Return the velocity in knots.
        """
        return self.as_meters_per_second() / self.MS_TO_KNOTS

    def as_miles_per_hour(self) -> float:
        """
        Return the velocity in miles per hour.
        """
        return self.as_meters_per_second() / self.MS_TO_MPH

    def as_mach(self) -> float:
        """
        Return the velocity in Mach.
        """
        return self.as_meters_per_second() / self.MS_TO_MACH

    def as_vector(self) -> np.ndarray:
        """
        Return the velocity as a 3D vector in meters per second.
        """
        return np.array([[self.as_meters_per_second()], [0], [0]])

    def is_zero(self) -> bool:
        """
        Return True if the velocity is zero, or very close to zero, meters per second.
        """
        return math.isclose(self.as_meters_per_second(), 0)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Velocity):
            return math.isclose(self.as_meters_per_second(), other.as_meters_per_second())
        if isinstance(other, (int, float)):
            return math.isclose(self.velocity, other)
        if isinstance(other, np.ndarray) and other.shape == (3, 1):
            return math.isclose(self.as_meters_per_second(), other[0, 0])
        return False

    def __sub__(self, other: object) -> 'Velocity':
        return __arithmetic_operation__(self, other, lambda x, y: x - y)

    def __add__(self, other: object) -> 'Velocity':
        return __arithmetic_operation__(self, other, lambda x, y: x + y)

    def __mul__(self, other: object) -> 'Velocity':
        return __arithmetic_operation__(self, other, lambda x, y: x * y)

    def __truediv__(self, other: object) -> 'Velocity':
        return __arithmetic_operation__(self, other, lambda x, y: x / y)

    def to_dict(self) -> dict:
        return {
            'velocity': self.velocity,
            'vtype': int(self.vtype)
        }

    @classmethod
    def from_dict(cls, dct: dict) -> 'Velocity':
        """
        Creates a Velocity object from a JSON dictionary.
        Args:
            json_data (dict): A dictionary containing the velocity information.

        Returns:
            Velocity: A Velocity object.
        """
        if not all(key in dct for key in ('velocity', 'vtype')):
            raise ValueError("Invalid dictionary format")
        return Velocity(dct['velocity'], Velocity.Type(dct['vtype']))


def __type_to_value__(self: Velocity, vtype: Velocity.Type):
    """Return the conversion method mapped to `Type`"""
    if vtype == Velocity.Type.MS:
        return self.as_meters_per_second()
    if vtype == Velocity.Type.FS:
        return self.as_feet_per_second()
    if vtype == Velocity.Type.KMH:
        return self.as_kilometers_per_hour()
    if vtype == Velocity.Type.KNOTS:
        return self.as_knots()
    if vtype == Velocity.Type.MPH:
        return self.as_miles_per_hour()
    if vtype == Velocity.Type.MACH:
        return self.as_mach()


def __arithmetic_operation__(left: Velocity, right: object, operation: Callable[[float, float], float]) -> 'Velocity':
    """Return the result of `operation`, using `left` and `right`.

    Args:
        left(Velocity): The left-hand object. The returned `Velocity` will have its vtype set to `left.vtype`.
        right(Velocity | int | float): The right-hand object used in the `operation`
        operation(Callable[[float, float], float]): The `operation` to be called using `left` and `right`.
        Most likely a lambda.
    """
    if isinstance(right, Velocity):
        ret = operation(left.velocity, __type_to_value__(right, left.vtype))
        return Velocity(ret, left.vtype)
    if isinstance(right, (int, float)):
        return Velocity(operation(left.velocity, right), left.vtype)
    return NotImplemented
