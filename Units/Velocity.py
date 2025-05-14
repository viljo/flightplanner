from enum import IntEnum
import math
from typing import Callable
import numpy as np


def speed_of_sound_at_altitude(altitude_m: float) -> float:
    """
    Estimate the speed of sound at a given altitude in meters.
    This is a rough approximation based on the International Standard Atmosphere.

    Args:
        altitude_m (float): Altitude in meters.

    Returns:
        float: Speed of sound in meters per second.
    """
    # Constants
    sea_level_speed_of_sound = 343  # m/s at sea level
    sea_level_temperature = 288.15  # Kelvin
    temperature_lapse_rate = -0.0065  # Kelvin/meter (up to 11 km)
    tropopause_altitude = 11000  # meters

    # Calculate temperature at altitude
    if altitude_m <= tropopause_altitude:
        temperature_at_altitude = sea_level_temperature + \
            temperature_lapse_rate * altitude_m
    else:
        # Above the tropopause, the temperature is assumed constant for simplicity
        temperature_at_altitude = sea_level_temperature + \
            temperature_lapse_rate * tropopause_altitude

    # Calculate speed of sound
    speed_of_sound = sea_level_speed_of_sound * \
        (temperature_at_altitude / sea_level_temperature) ** 0.5
    return speed_of_sound


def velocity_to_mach_with_altitude(velocity_m_s: float, altitude_m: float) -> float:
    """
    Convert velocity from meters per second to Mach number, considering altitude.

    Args:
        velocity_m_s (float): Velocity in meters per second.
        altitude_m (float): Altitude in meters.

    Returns:
        float: Mach number.
    """
    speed_of_sound = speed_of_sound_at_altitude(altitude_m)
    return velocity_m_s / speed_of_sound


class Velocity():
    """Wraps common velocity units and provides conversion methods."""

    class Unit(IntEnum):
        """Unit of velocity."""
        MS = 0
        FS = 1
        KPH = 2
        KNOTS = 3
        MPH = 4
        MACH = 5

        def __str__(self):
            match (self):
                case self.MS: return "m/s"
                case self.FS: return "ft/s"
                case self.KPH: return "kph"
                case self.KNOTS: return "kn"
                case self.MPH: return "mph"
                case self.MACH: return "mach"

    MS_TO_FS = 0.3048
    MS_TO_KPH = 0.277778
    MS_TO_KNOTS = 0.514444
    MS_TO_MPH = 0.44704
    MS_TO_MACH = 343.0

    def __init__(self, velocity: float, unit: Unit = Unit.MS, altitude: float = 0):
        """
        Initializes a `Velocity` object with the given velocity.
        Args:
            velocity (float): The velocity of the object.
            unit (Type): The type of the velocity unit.
        """

        self.unit = unit
        self.value = velocity
        self.altitude = altitude

    def as_meters_per_second(self) -> float:
        """
        Return the velocity in meters per second.
        """
        if self.unit == Velocity.Unit.MS:
            return self.value
        if self.unit == Velocity.Unit.FS:
            return self.value * self.MS_TO_FS
        if self.unit == Velocity.Unit.KPH:
            return self.value * self.MS_TO_KPH
        if self.unit == Velocity.Unit.KNOTS:
            return self.value * self.MS_TO_KNOTS
        if self.unit == Velocity.Unit.MPH:
            return self.value * self.MS_TO_MPH
        if self.unit == Velocity.Unit.MACH:
            return self.value * speed_of_sound_at_altitude(self.altitude)

        return self.value

    def as_feet_per_second(self) -> float:
        """
        Return the velocity in feet per second.
        """
        return self.as_meters_per_second() / self.MS_TO_FS

    def as_kilometers_per_hour(self) -> float:
        """
        Return the velocity in kilometers per hour.
        """
        return self.as_meters_per_second() / self.MS_TO_KPH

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
        Return the velocity in Mach at the given altitude.

        Args:
            Optional[altitude] (float): The altitude in meters.
        """
        return velocity_to_mach_with_altitude(self.as_meters_per_second(), self.altitude)

    def as_vector(self) -> np.ndarray:
        """
        Return the velocity as a 3D vector in meters per second.
        """
        return np.array(
            [
                [self.as_meters_per_second()],
                [0.0],
                [0.0]
            ]
        )

    def is_zero(self) -> bool:
        """
        Return True if the velocity is zero, or very close to zero, meters per second.
        """
        return math.isclose(self.as_meters_per_second(), 0)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Velocity):
            return math.isclose(self.as_meters_per_second(), other.as_meters_per_second())
        if isinstance(other, (int, float)):
            return math.isclose(self.value, other)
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
            'value': self.value,
            'unit': self.unit.value,
            'altitude': self.altitude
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
        if not all(key in dct for key in ('value', 'unit', 'altitude')):
            raise ValueError("Invalid dictionary format")
        return Velocity(dct['value'], Velocity.Unit(dct['unit']), altitude=dct['altitude'])


def __type_to_value__(self: Velocity, unit: Velocity.Unit):
    """Return the value using `Unit` as lookup table."""
    if unit == Velocity.Unit.MS:
        return self.as_meters_per_second()
    if unit == Velocity.Unit.FS:
        return self.as_feet_per_second()
    if unit == Velocity.Unit.KPH:
        return self.as_kilometers_per_hour()
    if unit == Velocity.Unit.KNOTS:
        return self.as_knots()
    if unit == Velocity.Unit.MPH:
        return self.as_miles_per_hour()
    if unit == Velocity.Unit.MACH:
        return self.as_mach()


def __arithmetic_operation__(left: Velocity, right: object, operation: Callable[[float, float], float]) -> 'Velocity':
    """Return the result of `operation`, using `left` and `right`.

    Args:
        left(Velocity): The left-hand object. The returned `Velocity` will have its unit set to `left.unit`.
        right(Velocity | int | float): The right-hand object used in the `operation`
        operation(Callable[[float, float], float]): The `operation` to be called using `left` and `right`.
        Most likely a lambda.
    """
    if isinstance(right, Velocity):
        ret = operation(left.value, __type_to_value__(right, left.unit))
        return Velocity(ret, left.unit, operation(left.altitude, left.altitude))
    if isinstance(right, (int, float)):
        return Velocity(operation(left.value, right), left.unit, left.altitude)
    return NotImplemented
