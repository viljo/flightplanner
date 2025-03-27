from enum import IntEnum
import math


class Temperature():
    """Wraps common temperature units and provides conversion methods."""

    CELSIUS_TO_KELVIN_OFFSET = 273.15
    CELSIUS_TO_FAHRENHEIT_OFFSET = 32
    CELSIUS_TO_FAHRENHEIT_RATIO = 9/5
    FAHRENHEIT_TO_CELSIUS_RATIO = 5/9
    FAHRENHEIT_TO_RANKINE_OFFSET = 459.67
    CELSIUS_TO_RANKINE_OFFSET = FAHRENHEIT_TO_RANKINE_OFFSET + \
        CELSIUS_TO_FAHRENHEIT_OFFSET

    class Type(IntEnum):
        """Unit of temperature."""
        KELVIN = 0
        CELSIUS = 1
        FAHRENHEIT = 2
        RANKINE = 3

    def __init__(self, temperature: float, ttype: Type = Type.KELVIN):
        """
        Initializes a `Temperature` object with the given temperature.
        Args:
            temperature (float): The temperature of the object.
        """
        self.ttype = ttype
        self.temperature = temperature

    def as_kelvin(self) -> float:
        """
        Return the temperature in kelvin.
        """
        if self.ttype == Temperature.Type.CELSIUS:
            return self.temperature + self.CELSIUS_TO_KELVIN_OFFSET
        if self.ttype == Temperature.Type.FAHRENHEIT:
            return (self.temperature + self.FAHRENHEIT_TO_RANKINE_OFFSET) * self.FAHRENHEIT_TO_CELSIUS_RATIO
        if self.ttype == Temperature.Type.RANKINE:
            return self.temperature * self.FAHRENHEIT_TO_CELSIUS_RATIO
        return self.temperature

    def as_celsius(self) -> float:
        """Converts the temperature of the `Temperature` object to Celsius."""
        if self.ttype == Temperature.Type.KELVIN:
            return self.temperature - self.CELSIUS_TO_KELVIN_OFFSET
        if self.ttype == Temperature.Type.FAHRENHEIT:
            return (self.temperature - self.CELSIUS_TO_FAHRENHEIT_OFFSET) * self.FAHRENHEIT_TO_CELSIUS_RATIO
        if self.ttype == Temperature.Type.RANKINE:
            return (self.temperature - self.CELSIUS_TO_RANKINE_OFFSET) * self.FAHRENHEIT_TO_CELSIUS_RATIO
        return self.temperature

    def as_fahrenheit(self) -> float:
        """Converts the temperature of the `Temperature` object to Fahrenheit."""
        if self.ttype == Temperature.Type.KELVIN:
            celsius = self.temperature - self.CELSIUS_TO_KELVIN_OFFSET
            return celsius * self.CELSIUS_TO_FAHRENHEIT_RATIO + self.CELSIUS_TO_FAHRENHEIT_OFFSET
        if self.ttype == Temperature.Type.CELSIUS:
            return self.temperature * self.CELSIUS_TO_FAHRENHEIT_RATIO + self.CELSIUS_TO_FAHRENHEIT_OFFSET
        if self.ttype == Temperature.Type.RANKINE:
            return self.temperature - self.FAHRENHEIT_TO_RANKINE_OFFSET
        return self.temperature

    def as_rankine(self) -> float:
        """Converts the temperature of the `Temperature` object to Rankine."""
        if self.ttype == Temperature.Type.CELSIUS:
            return self.temperature * self.CELSIUS_TO_FAHRENHEIT_RATIO + self.CELSIUS_TO_RANKINE_OFFSET
        if self.ttype == Temperature.Type.FAHRENHEIT:
            return self.temperature + self.FAHRENHEIT_TO_RANKINE_OFFSET
        if self.ttype == Temperature.Type.KELVIN:
            celsius = self.temperature - self.CELSIUS_TO_KELVIN_OFFSET
            return celsius * self.CELSIUS_TO_FAHRENHEIT_RATIO + self.CELSIUS_TO_RANKINE_OFFSET
        return self.temperature

    def __eq__(self, other: object) -> bool:
        """Compares two `Temperature` objects for equality."""
        if isinstance(other, Temperature):
            return math.isclose(self.as_kelvin(), other.as_kelvin())
        if isinstance(other, (int, float)):
            return math.isclose(self.temperature, other)
        return False

    def __lt__(self, other: object) -> bool:
        """Compares two `Temperature` objects for less than."""
        if isinstance(other, Temperature):
            return self.as_kelvin() < other.as_kelvin()
        if isinstance(other, (int, float)):
            return self.temperature < other
        return NotImplemented

    def __gt__(self, other: object) -> bool:
        """Compares two `Temperature` objects for greater than."""
        if isinstance(other, Temperature):
            return self.as_kelvin() > other.as_kelvin()
        if isinstance(other, (int, float)):
            return self.temperature > other
        return NotImplemented

    def __add__(self, other: object) -> 'Temperature':
        """Adds two `Temperature` objects or a `Temperature` object and a number."""
        if isinstance(other, Temperature):
            if self.ttype == Temperature.Type.CELSIUS:
                return Temperature(self.as_celsius() + other.as_celsius(), self.ttype)
            elif self.ttype == Temperature.Type.FAHRENHEIT:
                return Temperature(self.as_fahrenheit() + other.as_fahrenheit(), self.ttype)
            elif self.ttype == Temperature.Type.RANKINE:
                return Temperature(self.as_rankine() + other.as_rankine(), self.ttype)
            return Temperature(self.as_kelvin() + other.as_kelvin(), self.ttype)
        if isinstance(other, (int, float)):
            return Temperature(self.temperature + other, self.ttype)
        return NotImplemented

    def __sub__(self, other: object) -> 'Temperature':
        """Subtracts two `Temperature` objects or a `Temperature` object and a number."""
        if isinstance(other, Temperature):
            if self.ttype == Temperature.Type.CELSIUS:
                return Temperature(self.as_celsius() - other.as_celsius(), self.ttype)
            elif self.ttype == Temperature.Type.FAHRENHEIT:
                return Temperature(self.as_fahrenheit() - other.as_fahrenheit(), self.ttype)
            elif self.ttype == Temperature.Type.RANKINE:
                return Temperature(self.as_rankine() - other.as_rankine(), self.ttype)
            return Temperature(self.as_kelvin() - other.as_kelvin(), self.ttype)
        if isinstance(other, (int, float)):
            return Temperature(self.temperature - other, self.ttype)
        return NotImplemented

    def __radd__(self, other: object) -> 'Temperature':
        """Adds a number and a `Temperature` object."""
        if isinstance(other, (int, float)):
            return Temperature(self.temperature + other, self.ttype)
        return NotImplemented

    def __rsub__(self, other: object) -> 'Temperature':
        """Subtracts a `Temperature` object from a number."""
        if isinstance(other, (int, float)):
            return Temperature(other - self.temperature, self.ttype)
        return NotImplemented
