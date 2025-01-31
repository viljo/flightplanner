from enum import IntEnum
import math

class Temperature():
    """Wraps common temperature units and provides conversion methods."""

    CELSIUS_TO_KELVIN_OFFSET = 273.15
    CELSIUS_TO_FAHRENHEIT_OFFSET = 32
    CELSIUS_TO_FAHRENHEIT_RATIO = 9/5
    FAHRENHEIT_TO_CELSIUS_RATIO = 5/9
    FAHRENHEIT_TO_RANKINE_OFFSET = 459.67
    CELSIUS_TO_RANKINE_OFFSET = FAHRENHEIT_TO_RANKINE_OFFSET + CELSIUS_TO_FAHRENHEIT_OFFSET

    class Type(IntEnum):
        """Unit of temperature."""
        KELVIN = 0
        CELSIUS = 1
        FAHRENHEIT = 2
        RANKINE = 3

    def __init__(self, temperature: float, ttype: Type=Type.KELVIN):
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
        if self.ttype == Temperature.Type.KELVIN:
            return self.temperature
        if self.ttype == Temperature.Type.CELSIUS:
            return self.temperature + self.CELSIUS_TO_KELVIN_OFFSET
        if self.ttype == Temperature.Type.FAHRENHEIT:
            return (self.temperature + self.FAHRENHEIT_TO_RANKINE_OFFSET) * self.FAHRENHEIT_TO_CELSIUS_RATIO
        if self.ttype == Temperature.Type.RANKINE:
            return self.temperature * self.FAHRENHEIT_TO_CELSIUS_RATIO
        return self.temperature

    def as_celsius(self) -> 'Temperature':
        """
        Return the temperature in celsius.
        """
        return Temperature(self.as_kelvin() - self.CELSIUS_TO_KELVIN_OFFSET, Temperature.Type.CELSIUS)

    def as_fahrenheit(self) -> 'Temperature':
        """
        Return the temperature in fahrenheit.
        """
        return Temperature(self.as_kelvin() * self.CELSIUS_TO_FAHRENHEIT_RATIO - self.CELSIUS_TO_FAHRENHEIT_OFFSET, Temperature.Type.FAHRENHEIT)

    def as_rankine(self) -> 'Temperature':
        """
        Return the temperature in rankine.
        """
        return Temperature(self.as_kelvin() * self.FAHRENHEIT_TO_CELSIUS_RATIO, Temperature.Type.RANKINE)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Temperature):
            return math.isclose(self.as_celsius().temperature, other.as_celsius().temperature)
        if isinstance(other, (int, float)):
            return math.isclose(self.as_celsius().temperature, other)
        return False
        
