import pytest
from Units.Distance import Distance


def test_distance_default_type_is_meter():
    distance = Distance(10)
    assert distance.unit == Distance.Unit.M


def test_distance_as_feet():
    distance = Distance(10, Distance.Unit.FT)
    assert distance.as_feet() == 10


def test_distance_as_meters():
    distance = Distance(10, Distance.Unit.FT)
    assert distance.as_meters() == distance.value * \
        Distance.M_PER_FT 


def test_distance_as_miles():
    distance = Distance(10, Distance.Unit.FT)
    assert distance.as_miles() == distance.value/Distance.FT_PER_MI


def test_distance_subtract_returns_type_of_left():
    left = Distance(10, Distance.Unit.M)
    right = Distance(5, Distance.Unit.FT)
    ret = left - right
    assert ret.unit == left.unit == Distance.Unit.M
    assert ret.value == 10 - right.as_meters()


def test_distance_meters_to_feet():
    distance = Distance(10, Distance.Unit.M)
    assert distance.as_feet() == distance.value / Distance.M_PER_FT


def test_distance_miles_to_feet():
    distance = Distance(10, Distance.Unit.MI)
    assert distance.as_feet() == distance.value * Distance.FT_PER_MI


def test_distance_meters_to_miles():
    distance = Distance(10, Distance.Unit.M)
    assert distance.as_miles() == distance.value/Distance.M_PER_MI


def test_distance_miles_to_meters():
    distance = Distance(10, Distance.Unit.MI)
    assert distance.as_meters() == distance.value*Distance.M_PER_MI


def test_distance_add_returns_type_of_left():
    left = Distance(10, Distance.Unit.M)
    right = Distance(5, Distance.Unit.FT)
    ret = left + right
    assert ret.unit == left.unit == Distance.Unit.M
    assert ret.value == 10 + right.as_meters()


def test_distance_eq_returns_true_for_same_distance():
    left = Distance(10, Distance.Unit.M)
    right = Distance(10, Distance.Unit.M)
    assert left == right


def test_distance_eq_returns_true_for_value():
    left = Distance(10, Distance.Unit.M)
    assert left == 10
