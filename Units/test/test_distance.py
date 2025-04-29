import pytest
from Units.Distance import Distance


def test_distance_default_type_is_feet():
    distance = Distance(10)
    assert distance.unit == Distance.Unit.FEET


def test_distance_as_feet():
    distance = Distance(10, Distance.Unit.FEET)
    assert distance.as_feet() == 10


def test_distance_as_meters():
    distance = Distance(10, Distance.Unit.FEET)
    assert distance.as_meters() == distance.value / \
        Distance.FEET_TO_METER_RATIO  # pytest.approx(3.048)


def test_distance_as_miles():
    distance = Distance(10, Distance.Unit.FEET)
    assert distance.as_miles() == distance.value/Distance.FEET_TO_MILES_RATIO


def test_distance_subtract_returns_type_of_left():
    left = Distance(10, Distance.Unit.METERS)
    right = Distance(5, Distance.Unit.FEET)
    ret = left - right
    assert ret.unit == left.unit == Distance.Unit.METERS
    assert ret.value == pytest.approx(8.47600)


def test_distance_meters_to_feet():
    distance = Distance(10, Distance.Unit.METERS)
    assert distance.as_feet() == distance.value * Distance.FEET_TO_METER_RATIO


def test_distance_miles_to_feet():
    distance = Distance(10, Distance.Unit.MILES)
    assert distance.as_feet() == distance.value * Distance.FEET_TO_MILES_RATIO


def test_distance_meters_to_miles():
    distance = Distance(10, Distance.Unit.METERS)
    assert distance.as_miles() == pytest.approx((distance.value * Distance.FEET_TO_METER_RATIO) /
                                                Distance.FEET_TO_MILES_RATIO, 0.001)


def test_distance_miles_to_meters():
    distance = Distance(10, Distance.Unit.MILES)
    assert distance.as_meters() == pytest.approx((distance.value * Distance.FEET_TO_MILES_RATIO) /
                                                 Distance.FEET_TO_METER_RATIO, 0.001)


def test_distance_add_returns_type_of_left():
    left = Distance(10, Distance.Unit.METERS)
    right = Distance(5, Distance.Unit.FEET)
    ret = left + right
    assert ret.unit == left.unit == Distance.Unit.METERS
    assert ret.value == pytest.approx(11.524)


def test_distance_eq_returns_true_for_same_distance():
    left = Distance(10, Distance.Unit.METERS)
    right = Distance(10, Distance.Unit.METERS)
    assert left == right


def test_distance_eq_returns_true_for_value():
    left = Distance(10, Distance.Unit.METERS)
    assert left == 10
