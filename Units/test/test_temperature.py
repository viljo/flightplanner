#pylint: disable=missing-function-docstring
from Units import Temperature

t_c = Temperature(0, Temperature.Type.CELSIUS)

def test_temperature_celcius_to_fahrenheit():
    t = Temperature(0, Temperature.Type.CELSIUS)
    assert t.as_fahrenheit() == Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET

def test_temperature_kelvin_to_celsius():
    t = Temperature(Temperature.CELSIUS_TO_KELVIN_OFFSET, Temperature.Type.KELVIN)
    assert t.as_celsius() == 0

def test_temperature_celcius_to_kelvin():
    t = Temperature(0, Temperature.Type.CELSIUS)
    assert t.as_kelvin() == Temperature.CELSIUS_TO_KELVIN_OFFSET

def test_temperature_rankine_to_celsius():
    t = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET, Temperature.Type.RANKINE)
    assert t.as_celsius() == 0

def test_temperature_equality_same_units():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(100, Temperature.Type.CELSIUS)
    assert t1 == t2

def test_temperature_equality_different_units():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(32, Temperature.Type.FAHRENHEIT)
    assert t1 == t2

def test_temperature_inequality_same_units():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(101, Temperature.Type.CELSIUS)
    assert t1 != t2

def test_temperature_inequality_different_units():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET + 1, Temperature.Type.FAHRENHEIT)
    assert t1 != t2

def test_temperature_negative_celsius():
    t = Temperature(-40, Temperature.Type.CELSIUS)
    assert t.as_fahrenheit() == -40

def test_temperature_absolute_zero():
    t = Temperature(0, Temperature.Type.KELVIN)
    assert t == Temperature(-Temperature.CELSIUS_TO_KELVIN_OFFSET, Temperature.Type.CELSIUS)

def test_temperature_water_boiling():
    t = Temperature(100, Temperature.Type.CELSIUS)
    assert t == Temperature(212, Temperature.Type.FAHRENHEIT)

def test_temperature_water_freezing():
    t = Temperature(32, Temperature.Type.FAHRENHEIT)
    assert t == 32

def test_temperature_room_temp():
    t = Temperature(20, Temperature.Type.CELSIUS)
    assert t.as_kelvin() == 293.15

def test_temperature_rankine_conversion():
    t = Temperature(671.67, Temperature.Type.RANKINE)
    assert abs(t.as_celsius() - 100) < 0.1

def test_temperature_comparison():
    t1 = Temperature(50, Temperature.Type.CELSIUS)
    t2 = Temperature(323.15, Temperature.Type.KELVIN)
    assert t1 == t2

def test_temperature_extreme_heat():
    t = Temperature(1000, Temperature.Type.CELSIUS)
    assert t.as_kelvin() == 1273.15

def test_temperature_less_than_same_units():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(100, Temperature.Type.CELSIUS)
    assert t1 < t2

def test_temperature_less_than_different_units():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(212, Temperature.Type.FAHRENHEIT)  # 100°C
    assert t1 < t2

def test_temperature_less_than_numeric():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    assert t1 < 100

def test_temperature_greater_than_same_units():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(0, Temperature.Type.CELSIUS)
    assert t1 > t2

def test_temperature_greater_than_different_units():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(32, Temperature.Type.FAHRENHEIT)  # 0°C
    assert t1 > t2

def test_temperature_greater_than_numeric():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    assert t1 > 0

def test_temperature_add_same_units():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(100, Temperature.Type.CELSIUS)
    result = t1 + t2
    assert result.temperature == 100
    assert result.ttype == Temperature.Type.CELSIUS

def test_temperature_add_different_units():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(212, Temperature.Type.FAHRENHEIT)  # 100°C
    result = t1 + t2
    assert result.temperature == 100
    assert result.ttype == Temperature.Type.CELSIUS

def test_temperature_add_numeric():
    t = Temperature(0, Temperature.Type.CELSIUS)
    result = t + 100
    assert result.temperature == 100
    assert result.ttype == Temperature.Type.CELSIUS

def test_temperature_subtract_same_units():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(50, Temperature.Type.CELSIUS)
    result = t1 - t2
    assert result.temperature == 50
    assert result.ttype == Temperature.Type.CELSIUS

def test_temperature_subtract_different_units():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(32, Temperature.Type.FAHRENHEIT)  # 0°C
    result = t1 - t2
    assert result.temperature == 100
    assert result.ttype == Temperature.Type.CELSIUS

def test_temperature_subtract_numeric():
    t = Temperature(100, Temperature.Type.CELSIUS)
    result = t - 50
    assert result.temperature == 50
    assert result.ttype == Temperature.Type.CELSIUS
