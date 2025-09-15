# pylint disable=missing-function-docstring
# pylint disable=missing-module-docstring
import numpy as np
from Units.Velocity import Velocity, speed_of_sound_at_altitude, velocity_to_mach_with_altitude

#Values taken from baps design
height = [700, 1000, 2000, 3000, 6000, 9000, 12000]
mach = [0.29619, 0.29722, 0.30071, 0.30432, 0.31601, 0.32915, 0.33888]


def test_velocity_100_ms_to_mach_alt_700_m():
    assert np.isclose(velocity_to_mach_with_altitude(100, 1380), 0.29619)   #Should be an altitude of 700m


def test_velocity_100_ms_to_mach_alt_1000_m():
    assert np.isclose(velocity_to_mach_with_altitude(100, 1680), 0.29722)


def test_velocity_ms_to_fs():
    v = Velocity(1, Velocity.Unit.MS)
    assert v.as_feet_per_second() == 1/Velocity.MS_TO_FS


def test_velocity_fs_to_ms():
    v = Velocity(1, Velocity.Unit.FS)
    assert v.as_meters_per_second() == Velocity.MS_TO_FS


def test_velocity_kmh_to_ms():
    v = Velocity(1, Velocity.Unit.KPH)
    assert v.as_meters_per_second() == Velocity.MS_TO_KPH


def test_velocity_knots_to_ms():
    v = Velocity(1, Velocity.Unit.KNOTS)
    assert v.as_meters_per_second() == Velocity.MS_TO_KNOTS


def test_velocity_mph_to_ms():
    v = Velocity(1, Velocity.Unit.MPH)
    assert v.as_meters_per_second() == Velocity.MS_TO_MPH


def test_velocity_mach_to_ms():
    v = Velocity(1, Velocity.Unit.MACH)
    MS_TO_MACH_AT_SEA_LEVEL = 343.0
    assert v.as_meters_per_second() == MS_TO_MACH_AT_SEA_LEVEL


def test_velocity_mach_to_ms_altitude():
    v = Velocity(100, Velocity.Unit.MACH, 1000)
    expected = v.value * \
        speed_of_sound_at_altitude(v.altitude)
    assert v.as_meters_per_second() == expected


def test_velocity_as_mach_at_altitude():
    v = Velocity(100, Velocity.Unit.FS, 1000)
    assert v.as_mach() == v.as_meters_per_second() / \
        speed_of_sound_at_altitude(v.altitude)


def test_velocity_as_miles_per_hour():
    v = Velocity(100, Velocity.Unit.MS)
    assert v.as_miles_per_hour() == v.as_meters_per_second() / Velocity.MS_TO_MPH


def test_velocity_as_kilometers_per_hour():
    v = Velocity(100, Velocity.Unit.MS)
    assert v.as_kilometers_per_hour() == v.as_meters_per_second() / Velocity.MS_TO_KPH


def test_velocity_mach_as_knots_with_altitude():
    v = Velocity(100, Velocity.Unit.MACH, 1000)
    assert v.as_knots() == v.as_meters_per_second() / Velocity.MS_TO_KNOTS


def test_velocity_as_meters_per_second():
    v = Velocity(100, Velocity.Unit.MS)
    assert v.as_meters_per_second() == 100


def test_velocity_eq_same_units():
    v1 = Velocity(100, Velocity.Unit.MS)
    v2 = Velocity(100, Velocity.Unit.MS)
    assert v1 == v2


def test_velocity_eq_different_units():
    v1 = Velocity(1, Velocity.Unit.MS)
    v2 = Velocity(1/Velocity.MS_TO_FS, Velocity.Unit.FS)
    assert v1 == v2


def test_velocity_eq_numeric():
    v = Velocity(100, Velocity.Unit.MS)
    assert v == 100


def test_velocity_add_same_units():
    v1 = Velocity(100, Velocity.Unit.MS)
    v2 = Velocity(50, Velocity.Unit.MS)
    result = v1 + v2
    assert result.value == 150
    assert result.unit == Velocity.Unit.MS


def test_velocity_add_ms_and_fts_returns_ms():
    v1 = Velocity(1, Velocity.Unit.MS)
    v2 = Velocity(1, Velocity.Unit.FS)
    result = v1 + v2
    assert result.value == v1.as_meters_per_second() + v2.as_meters_per_second()
    assert result.unit == Velocity.Unit.MS


def test_velocity_add_kph_and_ms_returns_kph():
    v1 = Velocity(10, Velocity.Unit.KPH)
    v2 = Velocity(100, Velocity.Unit.MS)
    result = v1 + v2
    assert result.value == v1.as_kilometers_per_hour() + v2.as_kilometers_per_hour()
    assert result.unit == Velocity.Unit.KPH


def test_velocity_add_knots_and_fts_returns_knots():
    v1 = Velocity(10, Velocity.Unit.KNOTS)
    v2 = Velocity(100, Velocity.Unit.FS)
    result = v1 + v2
    assert result.value == v1.as_knots() + v2.as_knots()
    assert result.unit == Velocity.Unit.KNOTS


def test_velocity_add_mph_and_knots_returns_mph():
    v1 = Velocity(10, Velocity.Unit.MPH)
    v2 = Velocity(100, Velocity.Unit.FS)
    result = v1 + v2
    assert result.value == v1.as_miles_per_hour() + v2.as_miles_per_hour()
    assert result.unit == Velocity.Unit.MPH


def test_velocity_add_numeric_returns_unit_of_velocity():
    v = Velocity(100, Velocity.Unit.MPH)
    result = v + 50
    assert result.value == 150
    assert result.unit == Velocity.Unit.MPH


def test_velocity_div_scalar_returns_unit_of_velocity():
    v = Velocity(100, Velocity.Unit.MPH)
    result = v / 2
    assert result.value == 50
    assert result.unit == Velocity.Unit.MPH


def test_velocity_sub_same_units_returns_unit_of_first_operand():
    v1 = Velocity(100, Velocity.Unit.FS)
    v2 = Velocity(50, Velocity.Unit.MS)
    result = v1 - v2
    assert np.isclose(result.value, -64.04, atol=1e-2)
    assert result.unit == Velocity.Unit.FS


def test_velocity_sub_different_units_returns_unit_of_first_operand():
    v1 = Velocity(2, Velocity.Unit.MS)
    v2 = Velocity(1, Velocity.Unit.FS)
    result = v1 - v2
    assert result.value == 2 - Velocity.MS_TO_FS
    assert result.unit == Velocity.Unit.MS


def test_velocity_sub_numeric_returns_unit_of_first_operand():
    v = Velocity(100, Velocity.Unit.MS)
    result = v - 50
    assert result.value == 50
    assert result.unit == Velocity.Unit.MS


def test_velocity_as_vector_ms_along_x():
    v = Velocity(100, Velocity.Unit.MS)
    vec = v.as_vector()
    assert vec[0] == 100
    assert vec[1] == 0
    assert vec[2] == 0


def test_velocity_as_vector_fs():
    v = Velocity(100, Velocity.Unit.FS)
    vec = v.as_vector()
    assert vec[0] == v.as_meters_per_second()
    assert vec[1] == 0
    assert vec[2] == 0


def test_velocity_as_vector_kmh():
    v = Velocity(100, Velocity.Unit.KPH)
    vec = v.as_vector()
    assert vec[0] == v.as_meters_per_second()
    assert vec[1] == 0
    assert vec[2] == 0


def test_from_dict():
    v = Velocity.from_dict({"value": 100, "unit": Velocity.Unit.MS})
    assert v.value == 100
    assert v.unit == Velocity.Unit.MS


def test_to_dict():
    v = Velocity(100, Velocity.Unit.MS)
    d = v.to_dict()
    assert d["value"] == 100
    assert d["unit"] == Velocity.Unit.MS


def test_velocity_ms_as_vector():
    v = Velocity(100, Velocity.Unit.MS)
    assert v == np.array([[100], [0], [0]])


def test_velocity_eq_unknown_type_returns_false():
    v = Velocity(100, Velocity.Unit.MS)
    assert v != "not a velocity"


def test_velocity_is_zero_returns_true_for_zero_velocity():
    v = Velocity(0, Velocity.Unit.MS)
    assert v.is_zero()


def test_velocity_is_zero_returns_false_for_non_zero_velocity():
    v = Velocity(100, Velocity.Unit.MS)
    assert not v.is_zero()


def test_velocity_multiply_scalar_is_scalar_multiplication():
    v = Velocity(100, Velocity.Unit.MS)
    result = v * 2
    assert result.value == 200
    assert result.unit == Velocity.Unit.MS


def test_velocity_units_can_be_converted_to_string():
    assert str(Velocity.Unit.MS) == "m/s"
    assert str(Velocity.Unit.FS) == "ft/s"
    assert str(Velocity.Unit.KPH) == "kph"
    assert str(Velocity.Unit.KNOTS) == "kn"
    assert str(Velocity.Unit.MPH) == "mph"
    assert str(Velocity.Unit.MACH) == "mach"


def test_velocity_addition():
    v1 = Velocity(100, Velocity.Unit.MS)
    v2 = Velocity(90, Velocity.Unit.KPH)

    v3 = v1 + v2
    print(v3.as_meters_per_second())
    print(v3.unit)
    assert v3 == Velocity(125, Velocity.Unit.MS)