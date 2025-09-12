from enum import StrEnum
import math


class Distance:
    """
    A class for measuring distances.
    """
    M_PER_FT = 0.3048
    M_PER_MI = 1609.344
    FT_PER_MI = 5280

    class Unit(StrEnum):
        """
        The type of distance input.
        """
        M = "m"
        FT = "ft"   
        MI = "mi"

    def __init__(self, value: float, unit: Unit = Unit.M):
        self.value = value
        self.unit = unit

    def as_unit(self, distance_unit: Unit):
        """
        Converts distance to different unit.
        Args:
            distance_instance: Instance of the Distance class.
            new_distance_unit: New unit for distance.
        Returns:
            Distance
        """
        match distance_unit:
            case Distance.Unit.FT:
                return self.as_feet()
            case Distance.Unit.M:
                return self.as_meters()
            case Distance.Unit.MI:
                return self.as_miles()

    def as_feet(self) -> float:
        """
        Convert the distance to feet.
        """
        if self.unit == self.Unit.M:
            return self.value /self.M_PER_FT
        if self.unit == self.Unit.FT:
            return self.value
        if self.unit == self.Unit.MI:
            return self.value * self.FT_PER_MI
        raise ValueError(f"Unknown unit: {self.unit}")

    def as_meters(self) -> float:
        """
        Convert the distance to meters.
        """        
        if self.unit == self.Unit.M:
            return self.value
        if self.unit == self.Unit.FT:
            return self.value * self.M_PER_FT
        if self.unit == self.Unit.MI:
            return self.value * self.M_PER_MI
        raise ValueError(f"Unknown unit: {self.unit}")

    def as_miles(self) -> float:
        """
        Convert the distance to miles.
        """        
        if self.unit == self.Unit.M:
            return self.value / self.M_PER_MI
        if self.unit == self.Unit.FT:
            return self.value / self.FT_PER_MI
        if self.unit == self.Unit.MI:
            return self.value
        raise ValueError(f"Unknown unit: {self.unit}")

    def __eq__(self, value: object) -> bool:
        """
        Check if the distance is equal to another distance.
        """
        if isinstance(value, Distance):
            return math.isclose(self.as_meters(), value.as_meters())
        if isinstance(value, (float, int)):
            return math.isclose(self.value, value)
        return False

    def __sub__(self, value: object) -> 'Distance':
        """
        Subtract a distance from another distance.
        """
        if not isinstance(value, Distance):
            return self
        match self.unit:
            case self.Unit.M:
                return Distance(self.value - value.as_meters(), self.unit)
            case self.Unit.FT:
                return Distance(self.value - value.as_feet(), self.unit)
            case self.Unit.MI:
                return Distance(self.value - value.as_miles(), self.unit)

    def __add__(self, value: object) -> 'Distance':
        """
        Add a distance to another distance.
        """
        if not isinstance(value, Distance):
            return self
        match self.unit:            
            case self.Unit.M:
                return Distance(self.value + value.as_meters(), self.unit)
            case self.Unit.FT:
                return Distance(self.value + value.as_feet(), self.unit)
            case self.Unit.MI:
                return Distance(self.value + value.as_miles(), self.unit)

    @classmethod
    def from_dict(cls, data: dict) -> 'Distance':
        """
        Create a distance from a dictionary.
        """
        assert all(key in data for key in ["value", "unit"])
        return cls(data["value"], cls.Unit(data["unit"]))

    def to_dict(self) -> dict:
        """
        Convert the distance to a dictionary.
        """
        return {
            "value": self.value,
            "unit": self.unit
        }
