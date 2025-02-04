from enum import IntEnum
import math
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

    def __init__(self, velocity: float, vtype: Type=Type.MS):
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
            return math.isclose(self.as_meters_per_second(), other)
        if isinstance(other, np.ndarray) and other.shape == (3, 1):
            return math.isclose(self.as_meters_per_second(), other[0, 0])
        return False
    

    def __sub__(self, other: object) -> 'Velocity':
        if isinstance(other, Velocity):
            ret = self.velocity - other.__type_to_value__(self.vtype)
            return Velocity(ret, self.vtype)
            
        if isinstance(other, (int, float)):
            return Velocity(self.velocity - other, self.vtype)
        return NotImplemented

    def __add__(self, other: object) -> 'Velocity':
        if isinstance(other, Velocity):
            ret = self.velocity + other.__type_to_value__(self.vtype)
            return Velocity(ret, self.vtype)
        if isinstance(other, (int, float)):
            return Velocity(self.velocity + other, self.vtype)
        return NotImplemented

    def __type_to_value__(self, vtype:Type):
        """Return the conversion method mapped to `Type`"""
        if vtype == self.Type.MS:
            return self.as_meters_per_second()
        if vtype == self.Type.FS:
            return self.as_feet_per_second()
        if vtype == self.Type.KMH:
            return self.as_kilometers_per_hour()
        if vtype == self.Type.KNOTS:
            return self.as_knots()
        if vtype == self.Type.MPH:
            return self.as_miles_per_hour()
        if vtype == self.Type.MACH:
            return self.as_mach()
