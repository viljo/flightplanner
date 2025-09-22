import numpy as np
from Units.UnitBase import DisplayEnum, UnitConvertible


class Acceleration(UnitConvertible):
    """Wraps common acceleration units and provides conversion methods."""

    MS2_TO_FTS2_FACTOR = 0.3048

    class Unit(DisplayEnum):
        """Unit of acceleration."""
        MS2 = "m/s\u00B2"
        FS2 = "ft/s\u00B2"

        # convert any unit to meters per second squared (base unit)
    _to_base = {
        Unit.MS2: lambda v, ctx: v,
        Unit.FS2: lambda v, ctx: v * Acceleration.MS2_TO_FTS2_FACTOR
    }

    # convert meters (base unit) to target unit
    _from_base = {
        Unit.MS2: lambda v, ctx: v,
        Unit.FS2: lambda v, ctx: v / Acceleration.MS2_TO_FTS2_FACTOR
    }

    def as_meters_per_second_squared(self) -> float:
        """
        Return the acceleration in meters per second squared.
        """
        return self.to(Acceleration.Unit.MS2).value

    def as_feet_per_second_squared(self) -> float:
        """
        Return the acceleration in feet per second squared.
        """
        return self.to(Acceleration.Unit.FS2).value

    def as_vector(self) -> np.ndarray:
        """
        Return the acceleration as a 3D vector in meters per second squared.
        """
        return np.array([[self.as_meters_per_second_squared()], [0], [0]])
