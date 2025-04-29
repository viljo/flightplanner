# pylint disable=missing-function-docstring
# pylint disable=missing-module-docstring
from Units.Velocity import Velocity


def test_velocity_ms_to_fs():
    v = Velocity(1, Velocity.Unit.MS)
    assert v.as_feet_per_second() == 1/Velocity.MS_TO_FS


def test_velocity_fs_to_ms():
    v = Velocity(1, Velocity.Unit.FS)
    assert v.as_meters_per_second() == Velocity.MS_TO_FS


def test_velocity_kmh_to_ms():
    v = Velocity(1, Velocity.Unit.KMH)
    assert v.as_meters_per_second() == Velocity.MS_TO_KMH


def test_velocity_knots_to_ms():
    v = Velocity(1, Velocity.Unit.KNOTS)
    assert v.as_meters_per_second() == Velocity.MS_TO_KNOTS


def test_velocity_mph_to_ms():
    v = Velocity(1, Velocity.Unit.MPH)
    assert v.as_meters_per_second() == Velocity.MS_TO_MPH


def test_velocity_mach_to_ms():
    v = Velocity(1, Velocity.Unit.MACH)
    assert v.as_meters_per_second() == Velocity.MS_TO_MACH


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


def test_velocity_add_different_units():
    v1 = Velocity(1, Velocity.Unit.MS)
    v2 = Velocity(1, Velocity.Unit.FS)
    result = v1 + v2
    assert result.value == 1 + Velocity.MS_TO_FS
    assert result.unit == Velocity.Unit.MS


def test_velocity_add_numeric():
    v = Velocity(100, Velocity.Unit.MS)
    result = v + 50
    assert result.value == 150
    assert result.unit == Velocity.Unit.MS


def test_velocity_sub_same_units():
    v1 = Velocity(100, Velocity.Unit.MS)
    v2 = Velocity(50, Velocity.Unit.MS)
    result = v1 - v2
    assert result.value == 50
    assert result.unit == Velocity.Unit.MS


def test_velocity_sub_different_units():
    v1 = Velocity(2, Velocity.Unit.MS)
    v2 = Velocity(1, Velocity.Unit.FS)
    result = v1 - v2
    assert result.value == 2 - Velocity.MS_TO_FS
    assert result.unit == Velocity.Unit.MS


def test_velocity_sub_numeric():
    v = Velocity(100, Velocity.Unit.MS)
    result = v - 50
    assert result.value == 50
    assert result.unit == Velocity.Unit.MS


def test_velocity_as_vector_ms():
    v = Velocity(100, Velocity.Unit.MS)
    vec = v.as_vector()
    assert vec[0] == 100
    assert vec[1] == 0
    assert vec[2] == 0


def test_velocity_as_vector_fs():
    v = Velocity(100, Velocity.Unit.FS)
    vec = v.as_vector()
    assert vec[0] == 100 * Velocity.MS_TO_FS
    assert vec[1] == 0
    assert vec[2] == 0


def test_velocity_as_vector_kmh():
    v = Velocity(100, Velocity.Unit.KMH)
    vec = v.as_vector()
    assert vec[0] == 100 * Velocity.MS_TO_KMH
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
