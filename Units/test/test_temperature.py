from Units import Temperature
import math

t_c = Temperature(0, Temperature.Type.CELSIUS)

def test_temperature_celcius_to_fahrenheit():
    assert t_c.as_fahrenheit() == Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET

def test_temperature_kelvin_to_celsius():
    t = Temperature(Temperature.CELSIUS_TO_KELVIN_OFFSET, Temperature.Type.KELVIN)
    assert t_c == t

def test_temperature_celcius_to_kelvin():
    t = Temperature(0, Temperature.Type.CELSIUS)
    assert t.as_kelvin() == Temperature.CELSIUS_TO_KELVIN_OFFSET

def test_temperature_rankine_to_celsius():
    t_r = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET, Temperature.Type.RANKINE)
    assert t_r.as_celsius() == t_c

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
    t2 = Temperature(33, Temperature.Type.FAHRENHEIT)
    assert t1 != t2


