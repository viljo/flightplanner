import numpy as np
from Units import Acceleration

a = Acceleration(0, Acceleration.Unit.MS2)


def test_acceleration_meters_per_second_squared_to_feet_per_second_squared():
    assert a == 0


def test_acceleration_feet_per_second_squared_to_meters_per_second_squared():
    a_ftss = Acceleration(0, Acceleration.Unit.FS2)
    assert a == a_ftss


def test_acceleration_as_feet_per_second_squared():
    a_ftss = Acceleration(0, Acceleration.Unit.FS2)
    assert a_ftss.as_feet_per_second_squared() == 0


def test_acceleration_meters_per_second_squared_as_feet_per_second_squared_is_the_same():
    a = Acceleration(100, Acceleration.Unit.MS2)
    assert a.as_feet_per_second_squared() == 100/Acceleration.MS2_TO_FTS2_FACTOR


def test_acceleration_feet_per_second_squared_as_meters_per_second_squared_is_the_same():
    a_ftss = Acceleration(100, Acceleration.Unit.FS2)
    assert a_ftss.as_feet_per_second_squared() == 100


def test_acceleration_as_vector_is_retuned_as_meter_per_second_squared():
    a = Acceleration(100, Acceleration.Unit.FS2)
    assert np.allclose(
        a.as_vector(),
        np.array(
            [
                [100*Acceleration.MS2_TO_FTS2_FACTOR],
                [0],
                [0]
            ]
        )
    )


def test_acceleration_eq_unknowN_type_returns_false():
    a = Acceleration(100, Acceleration.Unit.MS2)
    assert a != "unknown"
