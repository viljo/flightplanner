import json
from enum import Enum
import math


class DisplayEnum(Enum):
    """Enum base: str(member) = str(member.value)."""

    def __str__(self):
        return str(self.value)

    def index(self):
        enum_values = [e.value for e in self.__class__]
        return enum_values.index(self.value)

    @classmethod
    def get_index(cls, index: int) -> 'DisplayEnum':
        enum_values = [e for e in cls]
        if index >= len(enum_values):
            raise ValueError(f"Unknown index {index} of {cls.__class__}")
        return enum_values[index]


class UnitConvertible:
    """
    Generic unit-convertible quantity.
    Subclasses must define:
      - Unit: Enum of units
      - _to_base: dict[Unit, Callable[[float, dict], float]]
      - _from_base: dict[Unit, Callable[[float, dict], float]]
    """

    def __init__(self, value: float, unit: Enum = None, context: dict = {}):
        self.value = value
        if unit is None:
            unit = type(self).Unit.get_index(0)
        self.unit = unit
        self.context = context

    def to_base(self) -> float:
        """Convert to base unit using context if needed."""
        return self._to_base[self.unit](self.value, self.context)

    @classmethod
    def from_base(cls, value: float, unit: Enum, context: dict = {}):
        return cls(cls._from_base[unit](value, context), unit, context)

    def to(self, unit: Enum):
        """Convert to another unit."""
        return type(self).from_base(self.to_base(), unit, self.context)

    def is_zero(self):
        return math.isclose(self.to_base(), 0)

    # --- Arithmetic ---
    def __add__(self, other):
        if isinstance(other, type(self)):
            base_sum = self.to_base() + other.to_base()
            return type(self).from_base(base_sum, self.unit, self.context.copy())
        if isinstance(other, (int, float)):
            return type(self)(self.value + other, self.unit, self.context.copy())
        return NotImplemented

    def __sub__(self, other):
        if isinstance(other, type(self)):
            base_sum = self.to_base() - other.to_base()
            return type(self).from_base(base_sum, self.unit, self.context.copy())
        if isinstance(other, (int, float)):
            return type(self)(self.value - other, self.unit, self.context.copy())
        return NotImplemented

    def __mul__(self, other):
        if isinstance(other, type(self)):
            base_sum = self.to_base() * other.to_base()
            return type(self).from_base(base_sum, self.unit, self.context.copy())
        if isinstance(other, (int, float)):
            return type(self)(self.to_base() * other, self.unit, self.context.copy())
        return NotImplemented

    def __truediv__(self, other):
        if isinstance(other, type(self)):
            base_diff = self.to_base() / other.to_base()
            return type(self).from_base(base_diff, self.unit, self.context.copy())
        if isinstance(other, (int | float)):
            return type(self).from_base(self.to_base() / other, self.unit, self.context.copy())
        return NotImplemented

    def __eq__(self, other):
        if isinstance(other, type(self)):
            # Compare in base units
            return math.isclose(self.to_base(), other.to_base())
        if isinstance(other, (int | float)):
            return math.isclose(self.to_base(), other)
        return False

    # --- JSON ---
    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_json(cls, s: str):
        data = json.loads(s)
        return cls.from_dict(data)

    def to_dict(self):
        return {
            "value": self.value,
            "unit": self.unit.value,
            "context": self.context
        }

    @classmethod
    def from_dict(cls, data: dict):
        unit = cls.Unit(data["unit"])
        return cls(data["value"], unit, data.get("context", {}))

    def __repr__(self):
        return f"{self.value} {self.unit} {self.context}"
