import pytest
import numpy as np
from FlightPath.FlightRelation import FlightRelation
from FlightPath.curve_calculations import rotationMatrix
from Units.Distance import Distance
from Units.Velocity import Velocity


DEFAULT_ID = "id"


@pytest.fixture
def empty_relation():
    return FlightRelation(
        DEFAULT_ID,
        {}
    )


def test_empty_relation_is_empty(empty_relation: FlightRelation):
    assert empty_relation.velocity() == Velocity(0)
    assert np.allclose(
        empty_relation.translation_vector(),
        np.array([[0], [0], [0]])
    )
    assert np.allclose(empty_relation.rotation(), np.eye(3))
    assert empty_relation.inclination() == 0
    assert empty_relation.heading() == 0
    assert empty_relation.distance() == 0
    assert empty_relation.time() == 0

    assert empty_relation.id == DEFAULT_ID
    assert empty_relation.value == {}


def test_relative_position_without_angle_of_attack_only_moves_y():

    relative_position = FlightRelation(
        DEFAULT_ID,
        {
            FlightRelation.Type.BY_DISTANCE: Distance(30, Distance.Unit.METERS),
            FlightRelation.Type.BY_ASPECT_ANGLE: np.radians(90),
            FlightRelation.Type.BY_DELTA_HEIGHT: Distance(20, Distance.Unit.METERS),
        }
    )
    assert np.allclose(
        relative_position.translation_vector(),
        np.array([[22.352], [0.612], [20.0]]), rtol=1e-2
    )


def test_relative_position_with_angle_of_attack_and_negative_height_only_moves_y():

    relative_position = FlightRelation(
        DEFAULT_ID,
        {
            FlightRelation.Type.BY_DISTANCE: Distance(200, Distance.Unit.METERS),
            FlightRelation.Type.BY_ASPECT_ANGLE: np.radians(45),
            FlightRelation.Type.BY_DELTA_HEIGHT: Distance(-100, Distance.Unit.METERS),
        }
    )
    assert np.allclose(
        relative_position.translation_vector(),
        np.array([[173.18], [2.374], [-100]]), rtol=0.01
    )


def test_relation_with_velocity_has_velocity():
    velocity_relation = FlightRelation(
        DEFAULT_ID,
        {
            FlightRelation.Type.BY_SPEED: Velocity(10),
        }
    )
    assert velocity_relation.velocity() == Velocity(10)


def test_relation_with_multiple_has_multiple():
    multiple_relation = FlightRelation(
        DEFAULT_ID,
        {
            FlightRelation.Type.BY_SPEED: Velocity(10),
            FlightRelation.Type.BY_ROTATION: rotationMatrix(np.radians(90), np.radians(20)),
            FlightRelation.Type.BY_DISTANCE: Distance(10, Distance.Unit.METERS),
            FlightRelation.Type.BY_TIME: 10,
            FlightRelation.Type.BY_ASPECT_ANGLE: np.radians(45),
        }
    )
    assert multiple_relation.velocity() == Velocity(10)
    assert multiple_relation.inclination() == 0
    assert multiple_relation.heading() == np.radians(90)
    assert multiple_relation.distance() == 10
    assert multiple_relation.time() == 10
    assert np.allclose(
        multiple_relation.rotation(),
        rotationMatrix(np.radians(90), np.radians(20))
    )
    assert np.allclose(
        multiple_relation.translation_vector(),
        np.array([[9.99], [0.137], [0]]),  # WTF?
        atol=1e-2
    )


def test_relation_equal_id_is_equality(empty_relation: FlightRelation):
    assert empty_relation == FlightRelation(
        DEFAULT_ID,
        {
            FlightRelation.Type.BY_SPEED: Velocity(10),
        }
    )


def test_realtion_equal_to_unknown_type_raises_type_error(empty_relation: FlightRelation):
    with pytest.raises(TypeError):
        _ = empty_relation == 5


def test_relation_equal_to_other_id_retuns_false(empty_relation: FlightRelation):
    assert empty_relation != FlightRelation(
        "other_id",
        {
            FlightRelation.Type.BY_DISTANCE: Distance(10)
        }
    )


def test_relation_equal_to_id_as_str_retuns_true(empty_relation: FlightRelation):
    assert empty_relation == DEFAULT_ID
