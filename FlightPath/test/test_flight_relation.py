import pytest
import numpy as np
from FlightPath.FlightRelation import FlightRelation
from FlightPath.curve_calculations import rotationMatrix
from Units.Distance import Distance
from Units.Velocity import Velocity
from FlightPath.Widgets.Components.CourseDifferenceInput import CourseDifference, AngleType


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
            FlightRelation.Type.BY_SIDE_ANGLE: 90,
            FlightRelation.Type.BY_DELTA_HEIGHT: Distance(20, Distance.Unit.METERS),
        }
    )
    assert np.allclose(
        relative_position.translation_vector(),
        np.array([[0.0], [-np.sqrt(30**2-20**2)], [20.0]])
    )


def test_relative_position_with_angle_of_attack_and_negative_height_only_moves_y():
    distance = 200
    dheight = -100
    angle = 45
    relative_position = FlightRelation(
        DEFAULT_ID,
        {
            FlightRelation.Type.BY_DISTANCE: Distance(distance, Distance.Unit.METERS),
            FlightRelation.Type.BY_SIDE_ANGLE: angle,
            FlightRelation.Type.BY_DELTA_HEIGHT: Distance(dheight, Distance.Unit.METERS),
        }
    )
    dist2d = np.sqrt(distance**2-dheight**2)
    assert np.allclose(
        relative_position.translation_vector(),
        np.array([[np.cos(-np.radians(angle))*dist2d], [np.sin(-np.radians(angle))*dist2d], [dheight]]), rtol=0.01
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
            FlightRelation.Type.BY_DISTANCE: Distance(10, Distance.Unit.METERS),
            FlightRelation.Type.BY_TIME: 10,
            FlightRelation.Type.BY_SIDE_ANGLE: 45,
            FlightRelation.Type.BY_COURSE_DIFFERENCE: CourseDifference(35, AngleType.COURSE_DIFFERENCE)
        }
    )
    assert multiple_relation.velocity() == Velocity(10)
    assert multiple_relation.inclination() == 0
    assert multiple_relation.heading() == 35
    assert multiple_relation.distance() == 10
    assert multiple_relation.time() == 10
    assert np.allclose(
        multiple_relation.rotation(),
        rotationMatrix(np.radians(35))
    )
    # assert np.allclose(
    #     multiple_relation.translation_vector(),
    #     np.array([[9.99], [0.137], [0]])
    # )


def test_relation_with_multiple_has_multiple():
    multiple_relation = FlightRelation(
        DEFAULT_ID,
        {
            FlightRelation.Type.BY_SPEED: Velocity(10),
            FlightRelation.Type.BY_DISTANCE: Distance(10, Distance.Unit.METERS),
            FlightRelation.Type.BY_TIME: 10,
            FlightRelation.Type.BY_SIDE_ANGLE: 45,
            FlightRelation.Type.BY_COURSE_DIFFERENCE: CourseDifference(35, AngleType.COURSE_DIFFERENCE)
        }
    )
    assert multiple_relation.velocity() == Velocity(10)
    assert multiple_relation.inclination() == 0
    assert multiple_relation.heading() == 35
    assert multiple_relation.distance() == 10
    assert multiple_relation.time() == 10
    assert np.allclose(
        multiple_relation.rotation(),
        rotationMatrix(np.radians(35))
    )
    assert np.allclose(
        multiple_relation.translation_vector(),
        np.array([[np.cos(-np.radians(45))*10], [np.sin(-np.radians(45))*10], [0]])
    )


def test_relation_equal_id_is_not_equality(empty_relation: FlightRelation):
    assert empty_relation != FlightRelation(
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


def test_relation_modify_delta_height_modifies_translation_vector():
    DISTANCE = 100.0
    DELTA_HEIGHT = 20.0

    relation = FlightRelation(
        DEFAULT_ID,
        {
            FlightRelation.Type.BY_DISTANCE: Distance(DISTANCE, Distance.Unit.METERS),
            FlightRelation.Type.BY_SIDE_ANGLE: 90,

        }
    )

    sa = -np.radians(relation.side_angle())

    assert np.allclose(
        relation.translation_vector(),
        np.array(
            [
                [DISTANCE * np.cos(sa)],
                [DISTANCE * np.sin(sa)],
                [0.0]
            ]
        ),
        rtol=10e-3
    )

    relation.value[FlightRelation.Type.BY_DELTA_HEIGHT] = Distance(
        DELTA_HEIGHT, Distance.Unit.METERS)

    distance_2d = np.sqrt(DISTANCE**2 - DELTA_HEIGHT**2)

    assert np.allclose(
        relation.translation_vector(),
        np.array(
            [
                [distance_2d*np.cos(sa)],
                [distance_2d*np.sin(sa)],
                [DELTA_HEIGHT],
            ]
        ),
        rtol=10e-3
    )

def test_relation_value_error_raised_when_delta_height_is_larger_than_distance():
    DISTANCE = 10.0
    DELTA_HEIGHT = 100.0
    with pytest.raises(ValueError) as valerr:
        relation = FlightRelation(
            DEFAULT_ID,
            {
                FlightRelation.Type.BY_DISTANCE: Distance(DISTANCE, Distance.Unit.METERS),
                FlightRelation.Type.BY_DELTA_HEIGHT: Distance(DELTA_HEIGHT, Distance.Unit.METERS),
                FlightRelation.Type.BY_SIDE_ANGLE: 90,

            }
        )
        assert valerr.value == "Height difference cannot be larger than the total distance"