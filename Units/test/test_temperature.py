# pylint: disable=missing-function-docstring
import math
import pytest
from Units import Temperature


@pytest.fixture
def zero_celsius():
    return Temperature(0, Temperature.Type.CELSIUS)


def test_temperature_celcius_to_fahrenheit(zero_celsius: Temperature):
    t = Temperature(0, Temperature.Type.CELSIUS)
    assert t.as_fahrenheit() == Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET


def test_temperature_kelvin_to_celsius():
    t = Temperature(Temperature.CELSIUS_TO_KELVIN_OFFSET,
                    Temperature.Type.KELVIN)
    assert t.as_celsius() == 0


def test_temperature_celcius_to_kelvin(zero_celsius: Temperature):

    assert zero_celsius.as_kelvin() == Temperature.CELSIUS_TO_KELVIN_OFFSET


def test_temperature_rankine_to_celsius(zero_celsius: Temperature):
    t = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET,
                    Temperature.Type.RANKINE)
    assert t.as_celsius() == 0


def test_temperature_equality_same_units():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(100, Temperature.Type.CELSIUS)
    assert t1 == t2


def test_temperature_equality_different_units(zero_celsius: Temperature):
    t2 = Temperature(32, Temperature.Type.FAHRENHEIT)
    assert zero_celsius == t2


def test_temperature_inequality_same_units():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(101, Temperature.Type.CELSIUS)
    assert t1 != t2


def test_temperature_inequality_different_units(zero_celsius: Temperature):
    t2 = Temperature(Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET +
                     1, Temperature.Type.FAHRENHEIT)
    assert zero_celsius != t2


def test_temperature_negative_celsius():
    t = Temperature(-40, Temperature.Type.CELSIUS)
    assert t.as_fahrenheit() == -40


def test_temperature_absolute_zero():
    t = Temperature(0, Temperature.Type.KELVIN)
    assert t == Temperature(-Temperature.CELSIUS_TO_KELVIN_OFFSET,
                            Temperature.Type.CELSIUS)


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


def test_temperature_less_than_same_units(zero_celsius: Temperature):
    t2 = Temperature(100, Temperature.Type.CELSIUS)
    assert zero_celsius < t2


def test_temperature_less_than_different_units(zero_celsius: Temperature):
    t2 = Temperature(212, Temperature.Type.FAHRENHEIT)  # 100°C
    assert zero_celsius < t2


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


def test_temperature_add_same_units(zero_celsius: Temperature):

    t2 = Temperature(100, Temperature.Type.CELSIUS)
    result = zero_celsius + t2
    assert result.temperature == 100
    assert result.ttype == Temperature.Type.CELSIUS


def test_temperature_add_different_units():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(212, Temperature.Type.FAHRENHEIT)  # 100°C
    result = t1 + t2
    assert result.temperature == 100
    assert result.ttype == Temperature.Type.CELSIUS


def test_temperature_add_numeric(zero_celsius: Temperature):
    result = zero_celsius + 100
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


def test_rankine_to_celsius():
    t = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET,
                    Temperature.Type.RANKINE)
    assert t.as_celsius() == 0


def test_rankine_to_kelvin():
    t = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET,
                    Temperature.Type.RANKINE)
    assert math.isclose(t.as_kelvin(), 273.15)


def test_kelvin_as_fahrenheit():
    t = Temperature(273.15, Temperature.Type.KELVIN)
    assert t.as_fahrenheit() == 32


def test_rankine_as_fahrenheit():
    t = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET,
                    Temperature.Type.RANKINE)
    assert t.as_fahrenheit() == 32


def test_fahrenheit_as_fahrenheit():
    t = Temperature(0, Temperature.Type.FAHRENHEIT)
    assert t.as_fahrenheit() == 0


def test_kelvin_as_rankine():
    t = Temperature(273.15, Temperature.Type.KELVIN)
    assert t.as_rankine() == Temperature.CELSIUS_TO_RANKINE_OFFSET


def test_celsius_as_rankine():
    t = Temperature(0, Temperature.Type.CELSIUS)
    assert t.as_rankine() == Temperature.CELSIUS_TO_RANKINE_OFFSET


def test_fahrenheit_as_rankine():
    t = Temperature(0, Temperature.Type.FAHRENHEIT)
    assert t.as_rankine() == Temperature.CELSIUS_TO_RANKINE_OFFSET - \
        Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET


def test_kelvin_as_kelvin():
    t = Temperature(Temperature.CELSIUS_TO_KELVIN_OFFSET,
                    Temperature.Type.KELVIN)
    assert t.as_kelvin() == Temperature.CELSIUS_TO_KELVIN_OFFSET


def test_rankine_as_rankine():
    t = Temperature(500,
                    Temperature.Type.RANKINE)
    assert t.as_rankine() == 500


def test_temperature_radd_numeric():
    t = Temperature(100, Temperature.Type.CELSIUS)
    result = 50 + t
    assert result.temperature == 150
    assert result.ttype == Temperature.Type.CELSIUS


def test_temperature_rsub_numeric():
    t = Temperature(50, Temperature.Type.CELSIUS)
    result = 100 - t
    assert result.temperature == 50
    assert result.ttype == Temperature.Type.CELSIUS


def test_temperature_add_kelvin():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(273.15, Temperature.Type.KELVIN)  # 0°C
    result = t1 + t2
    assert result.temperature == 0
    assert result.ttype == Temperature.Type.CELSIUS


def test_temperature_add_rankine():
    t1 = Temperature(0, Temperature.Type.CELSIUS)
    t2 = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET,
                     Temperature.Type.RANKINE)  # 0°C
    result = t1 + t2
    assert result.temperature == 0
    assert result.ttype == Temperature.Type.CELSIUS


def test_temperature_subtract_kelvin():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(273.15, Temperature.Type.KELVIN)  # 0°C
    result = t1 - t2
    assert result.temperature == 100
    assert result.ttype == Temperature.Type.CELSIUS


def test_temperature_subtract_rankine():
    t1 = Temperature(100, Temperature.Type.CELSIUS)
    t2 = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET,
                     Temperature.Type.RANKINE)  # 0°C
    result = t1 - t2
    assert result.temperature == 100
    assert result.ttype == Temperature.Type.CELSIUS


def test_temperature_add_fahrenheit_to_kelvin():
    t1 = Temperature(Temperature.CELSIUS_TO_KELVIN_OFFSET,
                     Temperature.Type.KELVIN)  # 0°C
    t2 = Temperature(Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET,
                     Temperature.Type.FAHRENHEIT)  # 0°C
    result = t1 + t2
    assert result.temperature == 546.3  # 2 x Temperature.CELSIUS_TO_KELVIN_OFFSET
    assert result.ttype == Temperature.Type.KELVIN


def test_temperature_subtract_fahrenheit_from_kelvin():
    t1 = Temperature(Temperature.CELSIUS_TO_KELVIN_OFFSET +
                     100, Temperature.Type.KELVIN)  # 100°C
    t2 = Temperature(Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET,
                     Temperature.Type.FAHRENHEIT)  # 0°C
    result = t1 - t2
    assert math.isclose(result.temperature, 100)
    assert result.ttype == Temperature.Type.KELVIN
    assert result == 100


def test_temperature_add_fahrenheit_to_rankine():
    t1 = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET,
                     Temperature.Type.RANKINE)  # 0°C
    t2 = Temperature(Temperature.CELSIUS_TO_FAHRENHEIT_OFFSET,
                     Temperature.Type.FAHRENHEIT)  # 0°C
    result = t1 + t2
    assert result.temperature == 983.34  # 2 x Temperature.CELSIUS_TO_RANKINE_OFFSET
    assert result.ttype == Temperature.Type.RANKINE


def test_subtract_celcius_from_rankine(zero_celsius: Temperature):
    t2 = Temperature(Temperature.CELSIUS_TO_RANKINE_OFFSET,
                     Temperature.Type.RANKINE)  # 0°C
    result = t2 - zero_celsius
    assert result.temperature == 0  # 2 x Temperature.CELSIUS_TO_RANKINE_OFFSET
    assert result.ttype == Temperature.Type.RANKINE
    assert result == 0


def test_temperature_add_fahrenheit_to_fahrenheit():
    t1 = Temperature(0, Temperature.Type.FAHRENHEIT)
    t2 = Temperature(0, Temperature.Type.FAHRENHEIT)
    result = t1 + t2
    assert result.temperature == 0
    assert result.ttype == Temperature.Type.FAHRENHEIT
    assert result == 0


def test_temperature_subtract_fahrenheit_from_fahrenheit():
    t1 = Temperature(0, Temperature.Type.FAHRENHEIT)
    t2 = Temperature(0, Temperature.Type.FAHRENHEIT)
    result = t1 - t2
    assert result.temperature == 0
    assert result.ttype == Temperature.Type.FAHRENHEIT
    assert result == 0


def test_temperature_and_bool_equals_returns_false(zero_celsius: Temperature):
    assert zero_celsius != "invalid"


def test_temperature_and_bool_not_equals_returns_false(zero_celsius: Temperature):
    assert zero_celsius != "invalid"


def test_subtract_unknown_type_from_temperature_raises_exception(zero_celsius: Temperature):
    with pytest.raises(TypeError):
        _ = zero_celsius - "invalid"


def test_add_unknown_type_to_temperature_raises_exception(zero_celsius: Temperature):
    with pytest.raises(TypeError):
        _ = zero_celsius + "invalid"


def test_add_temperature_to_unknown_type_raises_exception(zero_celsius: Temperature):
    with pytest.raises(TypeError):
        _ = "invalid" + zero_celsius


def test_subtract_temperature_from_unknown_type_raises_exception(zero_celsius: Temperature):
    with pytest.raises(TypeError):
        _ = "invalid" - zero_celsius


def test_temperature_is_less_than_unknown_type_raises_exception(zero_celsius: Temperature):
    with pytest.raises(TypeError):
        _ = zero_celsius < "invalid"


def test_temperature_is_greater_than_unknown_type_raises_exception(zero_celsius: Temperature):
    with pytest.raises(TypeError):
        _ = zero_celsius > "invalid"
