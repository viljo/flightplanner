from enum import StrEnum
import math


class Distance:
    """
    A class for measuring distances.
    """
    FEET_TO_METER_RATIO = 3.28084
    METER_TO_MILES_RATIO = 1609.34
    FEET_TO_MILES_RATIO = 5280

    class Unit(StrEnum):
        """
        The type of distance input.
        """
        FEET = "feet"
        METERS = "meters"
        MILES = "miles"

    def __init__(self, value: float, unit: Unit = Unit.FEET):
        self.value = value
        self.unit = unit

    def as_feet(self) -> float:
        """
        Convert the distance to feet.
        """
        if self.unit == self.Unit.FEET:
            return self.value
        if self.unit == self.Unit.METERS:
            return self.value * self.FEET_TO_METER_RATIO
        if self.unit == self.Unit.MILES:
            return self.value * self.FEET_TO_MILES_RATIO
        raise ValueError(f"Unknown unit: {self.unit}")

    def as_meters(self) -> float:
        """
        Convert the distance to meters.
        """
        if self.unit == self.Unit.FEET:
            return self.value / self.FEET_TO_METER_RATIO
        if self.unit == self.Unit.METERS:
            return self.value
        if self.unit == self.Unit.MILES:
            return self.value * self.METER_TO_MILES_RATIO
        raise ValueError(f"Unknown unit: {self.unit}")

    def as_miles(self) -> float:
        """
        Convert the distance to miles.
        """
        if self.unit == self.Unit.FEET:
            return self.value / self.FEET_TO_MILES_RATIO
        if self.unit == self.Unit.METERS:
            return self.value / self.METER_TO_MILES_RATIO
        if self.unit == self.Unit.MILES:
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
            case self.Unit.FEET:
                return Distance(self.value - value.as_feet(), self.unit)
            case self.Unit.METERS:
                return Distance(self.value - value.as_meters(), self.unit)
            case self.Unit.MILES:
                return Distance(self.value - value.as_miles(), self.unit)

    def __add__(self, value: object) -> 'Distance':
        """
        Add a distance to another distance.
        """
        if not isinstance(value, Distance):
            return self
        match self.unit:
            case self.Unit.FEET:
                return Distance(self.value + value.as_feet(), self.unit)
            case self.Unit.METERS:
                return Distance(self.value + value.as_meters(), self.unit)
            case self.Unit.MILES:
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
