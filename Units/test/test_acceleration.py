from Units import Acceleration

a = Acceleration(0, Acceleration.Type.MS2)

def test_acceleration_meters_per_second_squared_to_feet_per_second_squared():
    assert a == 0

def test_acceleration_feet_per_second_squared_to_meters_per_second_squared():
    a_fts = Acceleration(0, Acceleration.Type.FTS)
    assert a == a_fts