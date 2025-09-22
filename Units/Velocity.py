import math
import numpy as np

from Units import UnitBase


def speed_of_sound(altitude_m: float) -> float:
    """Speed of sound in m/s depending on altitude."""
    T0 = 288.15
    L = 0.0065
    gamma = 1.4
    R = 287.05
    T = max(T0 - L * altitude_m, 200)
    return (gamma * R * T) ** 0.5


class Velocity(UnitBase.UnitConvertible):
    """Wraps common velocity units and provides conversion methods."""

    MS_TO_FS = 0.3048
    MS_TO_KPH = 1/3.6
    MS_TO_KNOTS = 1.852/3.6
    MS_TO_MPH = 0.44704

    class Unit(UnitBase.DisplayEnum):
        """Unit of velocity."""

        MS = "m/s"
        FS = "ft/s"
        KPH = "kph"
        KNOTS = "kn"
        MPH = "mph"
        MACH = "mach"

        @classmethod
        def from_string(cls, string_value):
            """Convert a string to the corresponding Unit Enum value."""
            string_to_unit = {
                "m/s": cls.MS,
                "ft/s": cls.FS,
                "kph": cls.KPH,
                "kn": cls.KNOTS,
                "mph": cls.MPH,
                "mach": cls.MACH,
            }

            try:
                return string_to_unit[string_value]
            except KeyError:
                raise ValueError(f"'{string_value}' is not a valid Unit.")

    _to_base = {
        Unit.MS: lambda v, ctx: v,
        Unit.FS: lambda v, ctx: v * Velocity.MS_TO_FS,
        Unit.KPH: lambda v, ctx: v * Velocity.MS_TO_KPH,
        Unit.KNOTS: lambda v, ctx: v * Velocity.MS_TO_KNOTS,
        Unit.MPH: lambda v, ctx: v * Velocity.MS_TO_MPH,
        Unit.MACH: lambda v, ctx: v * speed_of_sound(ctx.get("altitude_m", 0)),
    }

    _from_base = {
        Unit.MS: lambda v, ctx: v,
        Unit.FS: lambda v, ctx: v / Velocity.MS_TO_FS,
        Unit.KPH: lambda v, ctx: v / Velocity.MS_TO_KPH,
        Unit.KNOTS: lambda v, ctx: v / Velocity.MS_TO_KNOTS,
        Unit.MPH: lambda v, ctx: v / Velocity.MS_TO_MPH,
        Unit.MACH: lambda v, ctx: v / speed_of_sound(ctx.get("altitude_m", 0)),
    }

    def as_unit(self, speed_unit: Unit):
        """
        Takes a Velocity instance and returns the speed in the input unit.
        Args:
            velocity_instance: Instance of the Velocity class.
            speed_unit (Velocity.Unit): Unit for input speed.
        Returns:
            Speed.
        """
        match speed_unit:
            case Velocity.Unit.MS:
                return self.as_meters_per_second()
            case Velocity.Unit.FS:
                return self.as_feet_per_second()
            case Velocity.Unit.KPH:
                return self.as_kilometers_per_hour()
            case Velocity.Unit.KNOTS:
                return self.as_knots()
            case Velocity.Unit.MPH:
                return self.as_miles_per_hour()

    def as_meters_per_second(self) -> float:
        """
        Return the velocity in meters per second.
        """
        return self.to_base()

    def as_feet_per_second(self) -> float:
        """
        Return the velocity in feet per second.
        """
        return self.to(self.Unit.FS).value

    def as_kilometers_per_hour(self) -> float:
        """
        Return the velocity in kilometers per hour.
        """
        return self.to(self.Unit.KPH).value

    def as_knots(self) -> float:
        """
        Return the velocity in knots.
        """
        return self.to(self.Unit.KNOTS).value

    def as_miles_per_hour(self) -> float:
        """
        Return the velocity in miles per hour.
        """
        return self.to(self.Unit.MPH).value

    def as_mach(self) -> float:
        """
        Return the velocity in Mach at the given altitude.

        Args:
            Optional[altitude] (float): The altitude in meters.
        """
        return self.to(self.Unit.MACH).value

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

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Velocity):
            return math.isclose(self.as_meters_per_second(), other.as_meters_per_second())
        if isinstance(other, (int, float)):
            return math.isclose(self.value, other)
        if isinstance(other, np.ndarray) and other.shape == (3, 1):
            return math.isclose(self.as_meters_per_second(), other[0, 0])
        return False
