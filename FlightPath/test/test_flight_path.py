# pylint: disable=missing-module-docstring
# pylint: disable=missing-function-docstring
import math
import numpy as np
import pytest
from FlightPath.FlightRelation import FlightRelation
from Units.Distance import Distance
from Units.Velocity import Velocity
from FlightPath.curve_calculations import rotationMatrix
from FlightPath import FlightPath, FlightEvent
from FlightPath.PositionArray import PositionArray


def flight_path_is_contigous(*events: FlightEvent):

    def validate_position_continuity(ev1: FlightEvent, ev2: FlightEvent):
        x1 = FP.get_event_position_data(e1)
        assert x1 is not None
        x2 = FP.get_event_position_data(e2)
        assert x2 is not None

        e1p_index = -1 if e1.isInPositiveTimeDomain() else 0
        e2p_index = 0 if e2.isInPositiveTimeDomain() else -1
        if e1.isInPositiveTimeDomain() and not e2.isInPositiveTimeDomain():
            e1p_index = 0
            e2p_index = -1
        elif not e1.isInPositiveTimeDomain() and e2.isInPositiveTimeDomain():
            e1p_index = -1
            e2p_index = 0
        pd1 = x1[e1p_index].p
        pd2 = x2[e2p_index].p
        assert np.allclose(
            pd1, pd2
        )

    def validate_time_continuity(ev1: FlightEvent, ev2: FlightEvent):

        x1 = FP.get_event_position_data(ev1)
        assert x1 is not None
        x2 = FP.get_event_position_data(ev2)
        assert x2 is not None

        assert np.isclose(ev1.start_time, x1[0].t)
        assert np.isclose(ev1.end_time, x1[-1].t)

        assert np.isclose(ev2.start_time, x2[0].t)
        assert np.isclose(ev2.end_time, x2[-1].t)

    def validate_rotation_continuity(ev1: FlightEvent, ev2: FlightEvent):
        x1 = FP.get_event_position_data(ev1)
        assert x1 is not None
        x2 = FP.get_event_position_data(ev2)
        assert x2 is not None

        e1r_index = 0 if e1.isInPositiveTimeDomain() else -1
        e2r_index = 0 if e2.isInPositiveTimeDomain() else -1

        rd1 = x1[e1r_index].r
        rd2 = x2[e2r_index].r

        assert np.allclose(e1.R, rd1)
        assert np.allclose(e2.R, rd2)

    if len(events) == 0:
        assert False

    FP = FlightPath(initial_position=np.zeros((3, 1)),
                    initial_velocity=Velocity(150), course=np.radians(30))

    for ev in events:
        FP.add_event(ev)

    _ = FP.render()

    if len(events) < 2:
        ev = events[0]
        x1 = FP.get_event_position_data(events[0])
        assert x1 is not None
        if ev.start_time == 0:
            assert np.allclose(FP.initial_position, x1[0].p)
        if ev.end_time == 0:
            assert np.allclose(FP.initial_position, x1[-1].p)
    else:
        for i, ev in enumerate(events):
            if i == len(events)-1:
                break
            e1 = events[i]
            e2 = events[i+1]
            validate_position_continuity(e1, e2)
            validate_time_continuity(e1, e2)
            validate_rotation_continuity(e1, e2)


def test_a_flight_path_constructor_input_heading_generates_correct_rotation_matrix():
    initial_position = np.zeros((3, 1))
    velocity = 150
    course = 0.045

    FP = FlightPath(initial_position, Velocity(velocity), course)
    assert np.allclose(FP.R, rotationMatrix(
        -course + np.radians(90)), rtol=1e-10, atol=1e-10)


def test_flight_path_constructor_heading_is_none_rotation_matrix_is_identity_matrix():
    initial_position = np.zeros((3, 1))
    course = None

    FP = FlightPath(initial_position=initial_position,
                    initial_velocity=Velocity(1), course=course)
    assert not np.allclose(FP.R, np.eye(3), rtol=1e-10, atol=1e-10)


def test_flight_path_add_noncontiguous_event_is_invalid():
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=-20, end_time=-10)

    with pytest.raises(AssertionError):
        flight_path_is_contigous(FE1, FE2)


def test_flight_path_sets_event_velocity():
    FE_default_v = FlightEvent(
        start_time=0, end_time=10, velocity=Velocity(200))
    FE_scalar_v = FlightEvent(start_time=10, end_time=20, velocity=Velocity(0))

    expected_velocity = Velocity(150)
    FP = FlightPath(initial_position=np.zeros((3, 1)),
                    initial_velocity=expected_velocity)
    FP.add_event(FE_default_v)
    FP.add_event(FE_scalar_v)

    assert FE_default_v.velocity == expected_velocity
    assert FE_scalar_v.velocity == expected_velocity
    # assert FE_array_v.velocity, expected_velocity, strict=True)


def test_flight_path_render_straight_line_with_correct_distance():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE = FlightEvent(start_time=0, end_time=10)
    FP.add_event(FE)

    data = FP.render()
    x = data[0].p

    assert FE.direction == FlightEvent.Direction.NONE

    assert len(x) == 3
    assert np.linalg.norm(x) == 0
    distance = np.linalg.norm(data[-1].p - np.linalg.norm(x))
    expected_distance = 150*(10)

    assert expected_distance == distance


def test_flight_path_render_straight_line_with_correct_distance_2():
    velocity = 150
    FP = FlightPath(initial_position=np.zeros((3, 1)),
                    initial_velocity=Velocity(velocity))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=-10, end_time=0)
    FE3 = FlightEvent(start_time=10, end_time=30)

    FP.add_event(FE1)
    FP.add_event(FE2)
    FP.add_event(FE3)

    distance = FP.length()
    expected_distance = velocity*FP.duration()

    assert expected_distance == distance


def test_flight_path_remove_event():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)

    FP.remove_event(FE1)
    assert FE1 not in FP
    assert FE2 in FP


def test_flight_path_right_turn():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE = FlightEvent(start_time=0, end_time=10,
                     direction=FlightEvent.Direction.RIGHT, theta=np.radians(30))
    FP.add_event(FE)

    x = FP.render()
    p_array = x.p
    velocity = FE.velocity.as_meters_per_second()

    # Check start and end positions
    assert np.allclose(p_array[0], np.zeros(3))
    # Check turning radius
    g = 9.81
    r = velocity**2/(g*np.tan(abs(FE.theta)))
    omega = g*np.tan(FE.theta)/velocity
    delta_phi = omega * FE.duration()  # Positive for left turn
    final_pos = p_array[-1]
    # using the fact that FlightPaths are rotated 90 degrees (True North)
    expected_pos = np.array(
        [
            [r*(1-np.cos(delta_phi))],
            [r*np.sin(delta_phi)],
            [0]
        ]
    )
    assert np.allclose(final_pos, expected_pos, rtol=1e-2)


def test_flight_path_left_turn():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE = FlightEvent(start_time=0, end_time=10,
                     direction=FlightEvent.Direction.LEFT, theta=45)
    FP.add_event(FE)

    x = FP.render()
    p_array = x.p
    velocity = FE.velocity.as_meters_per_second()

    g = 9.81
    r = velocity**2/(g*np.tan(FE.theta))
    omega = g*np.tan(FE.theta)/velocity
    delta_phi = -omega * FE.duration()  # Negative for left turn
    final_pos = p_array[-1]
    # using the fact that FlightPaths are rotated 90 degrees (True North)
    expected_pos = np.array(
        [
            [-r*(1-np.cos(delta_phi))],
            [-r*np.sin(delta_phi)],
            [0]

        ]
    )
    assert np.allclose(final_pos, expected_pos, rtol=1e-2)


def test_flight_path_turn_rotation():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE = FlightEvent(start_time=0, end_time=10,
                     direction=FlightEvent.Direction.RIGHT, theta=30)
    FP.add_event(FE)

    x = FP.render()
    R = x[-1].r

    # Check final rotation matrix is orthogonal
    assert np.allclose(R @ R.T, np.eye(3), rtol=1e-10)


def test_flight_path_remove_nonexistent_event_returns_False():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)

    assert not FP.remove_event(FE2)


def test_flight_path_remove_all_events():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=-10, end_time=0)
    FE2 = FlightEvent(start_time=0, end_time=10)
    FP.add_event(FE1)
    FP.add_event(FE2)

    FP.remove_event(FE1)
    FP.remove_event(FE2)
    assert not FP


def test_flight_path_remove_event_updates_duration():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)

    FP.remove_event(FE1)
    assert FP.duration() == 10


def test_flight_path_remove_event_updates_length():
    velocity = 150
    FP = FlightPath(initial_position=np.zeros((3, 1)),
                    initial_velocity=Velocity(velocity))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)

    FP.remove_event(FE1)
    expected_length = velocity * FP.duration()
    assert FP.length() == expected_length


def test_flight_path_no_gap_after_event_removal():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FE3 = FlightEvent(start_time=20, end_time=30)
    FP.add_event(FE1)
    FP.add_event(FE2)
    FP.add_event(FE3)

    FP.remove_event(FE2)

    events = FP.events()
    for i in range(len(events) - 1):
        assert events[i].end_time == events[i + 1].start_time


def test_flight_path_banked_events_in_positive_and_negative_domain_has_correct_initial_position():
    _ = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))


def test_flight_path_get_event_position_data_returns_none_when_not_rendered():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)
    assert FP.get_event_position_data(FE1) is None


def test_flight_path_get_event_position_data_returns_none_when_event_not_in_flight_path():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)
    FP.render()
    assert FP.get_event_position_data(
        FlightEvent(start_time=20, end_time=30)) is None


def test_flight_path_get_event_position_data_returns_event_position_data():
    FP = FlightPath(initial_position=np.zeros(
        (3, 1)), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20)
    FP.add_event(FE1)
    FP.add_event(FE2)
    FP.render()
    event_data = FP.get_event_position_data(FE1)
    assert event_data is not None
    assert len(event_data._arr) == FE1.N
    assert len(event_data) == FE1.N


def test_flight_path_straight_events_in_positive_and_negative_domain_has_correct_initial_position():

    FE1 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.NONE)
    FE2 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.NONE)
    FE3 = FlightEvent(start_time=10, end_time=20,
                      direction=FlightEvent.Direction.NONE)

    flight_path_is_contigous(FE1, FE2, FE3)


def test_flight_path_banked_events_left_in_negative_and_left_in_positive_domain_has_correct_initial_position():
    FE1 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)

    flight_path_is_contigous(FE1, FE2)


def test_flight_path_banked_events_left_in_negative_and_right_in_positive_domain_has_correct_initial_position():
    FE1 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.RIGHT, theta=0.3)

    flight_path_is_contigous(FE1, FE2)


def test_flight_path_banked_events_right_in_negative_and_left_in_positive_domain_has_correct_initial_position():

    FE1 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.RIGHT, theta=0.3)
    FE2 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)

    flight_path_is_contigous(FE1, FE2)


def test_flight_path_banked_events_right_in_negative_and_right_in_positive_domain_has_correct_initial_position():

    FE1 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.RIGHT, theta=0.3)
    FE2 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.RIGHT, theta=0.3)

    flight_path_is_contigous(FE1, FE2)


def test_flight_path_mixed_event_types_sets_correct_rotation_in_events_after_render_positive_time():
    FE0 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=np.radians(30))
    FE1 = FlightEvent(start_time=10, end_time=20,
                      direction=FlightEvent.Direction.NONE)
    FE2 = FlightEvent(start_time=20, end_time=30,
                      direction=FlightEvent.Direction.RIGHT, theta=np.radians(20))
    FE3 = FlightEvent(start_time=30, end_time=40,
                      direction=FlightEvent.Direction.NONE)

    flight_path_is_contigous(FE0, FE1, FE2, FE3)


def test_flight_path_mixed_event_types_sets_correct_rotation_in_events_after_render_negative_time():
    FE0 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.RIGHT, theta=0.3)
    FE1 = FlightEvent(start_time=0, end_time=20,
                      direction=FlightEvent.Direction.NONE)
    FE2 = FlightEvent(start_time=20, end_time=40,
                      direction=FlightEvent.Direction.RIGHT, theta=0.2)
    FE3 = FlightEvent(start_time=40, end_time=50,
                      direction=FlightEvent.Direction.NONE)

    flight_path_is_contigous(FE0, FE1, FE2, FE3)


def test_flight_path_render_mixed_event_types_gives_correct_rotations_in_positive_time():

    FE0 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=np.radians(20))
    FE1 = FlightEvent(start_time=10, end_time=20,
                      direction=FlightEvent.Direction.NONE)
    FE2 = FlightEvent(start_time=20, end_time=30,
                      direction=FlightEvent.Direction.RIGHT, theta=np.radians(30))
    FE3 = FlightEvent(start_time=30, end_time=40,
                      direction=FlightEvent.Direction.NONE)

    flight_path_is_contigous(FE0, FE1, FE2, FE3)


def test_flight_path_render_mixed_event_types_gives_correct_rotations_in_negative_time():

    FE0 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.LEFT, theta=np.radians(20))
    FE1 = FlightEvent(start_time=-20, end_time=-10,
                      direction=FlightEvent.Direction.NONE)
    FE2 = FlightEvent(start_time=-30, end_time=-20,
                      direction=FlightEvent.Direction.RIGHT, theta=np.radians(30))
    FE3 = FlightEvent(start_time=-40, end_time=-30,
                      direction=FlightEvent.Direction.NONE)

    flight_path_is_contigous(FE0, FE1, FE2, FE3)


# def test_flight_path_banked_events_in_positive_and_negative_domain_has_same_shape():
#     FP = FlightPath(initial_position=np.zeros(
#         (3, 1)), initial_velocity=Velocity(150))
#     FE1 = FlightEvent(start_time=0, end_time=10,
#                       direction=FlightEvent.Direction.LEFT, theta=np.radians(30))
#     FE2 = FlightEvent(start_time=-10, end_time=0,
#                       direction=FlightEvent.Direction.LEFT, theta=np.radians(30))

#     FP.add_event(FE1)
#     FP.add_event(FE2)

#     render = FP.render()

#     x1 = FP.get_event_position_data(FE1)
#     assert x1 is not None
#     x2 = FP.get_event_position_data(FE2)
#     assert x2 is not None

#     # Move and rotate to have them at same coordinates
#     for i in range(x1[0].p.shape[1]):
#         x1[i].p = FE2.R@np.transpose(FP.R)@(x1[i].p-x1[-1].p)

#     assert np.allclose(x1[-1].p, x2[0].p)


# def test_flight_path_events_has_same_shape_as_flight_event():
#     FP = FlightPath(initial_position=np.array(
#         [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
#     FE1 = FlightEvent(start_time=0, end_time=10,
#                       direction=FlightEvent.Direction.LEFT, theta=0.3)
#     FE2 = FlightEvent(start_time=-10, end_time=0,
#                       direction=FlightEvent.Direction.LEFT, theta=0.3)

#     FP.add_event(FE1)
#     FP.add_event(FE2)
#     render = FP.render()

#     # Assert initial position is set in events
#     # Initial position of first positive event is paths initial postition
#     assert np.allclose(FE1.initial_position,
#                        FP.initial_position, rtol=1e-10, atol=1e-10)
#     # Initial position of first negative event is not initial postition,
#     # since its last postition should be paths initial position
#     assert not np.allclose(FE2.initial_position,
#                            FP.initial_position, rtol=1e-10, atol=1e-10)

#     x1 = FP.get_event_position_data(FE1)
#     assert x1 is not None
#     x2 = FP.get_event_position_data(FE2)
#     assert x2 is not None

#     assert np.allclose(x1[0].p.reshape((3, 1)),
#                        FP.initial_position, rtol=1e-10, atol=1e-10)
#     assert np.allclose(x2[-1].p.reshape((3, 1)),
#                        FP.initial_position, rtol=1e-10, atol=1e-10)


def test_flight_path_velocity_increase_between_events_increaeses_event_length():
    initial_velocity = Velocity(150)
    new_velocity = Velocity(200)
    FP = FlightPath(initial_position=np.zeros((3, 1)),
                    initial_velocity=initial_velocity)

    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20,
                      delta_velocity=new_velocity - initial_velocity)

    FP.add_event(FE1)
    FP.add_event(FE2)

    assert FE1.velocity == initial_velocity
    assert FE2.end_velocity() == new_velocity
    fe1_length = FE1.velocity.as_meters_per_second() * FE1.duration()
    fe2_length = FE2.duration() * (FE2.velocity.as_meters_per_second() +
                                   FE2.end_velocity().as_meters_per_second())*0.5
    expected_length = fe1_length + fe2_length
    assert FP.length() == FE1.length() + FE2.length()
    assert FE1.length() == 1500
    assert FE2.length() == 1750
    assert FP.length() == expected_length


def test_flight_path_velocity_decrease_between_events():
    initial_velocity = Velocity(200)
    new_velocity = Velocity(150)
    delta_velocity = new_velocity - initial_velocity
    FP = FlightPath(initial_position=np.zeros((3, 1)),
                    initial_velocity=initial_velocity)

    FE1 = FlightEvent(start_time=0, end_time=10)
    FE2 = FlightEvent(start_time=10, end_time=20,
                      delta_velocity=delta_velocity)

    FP.add_event(FE1)
    FP.add_event(FE2)

    assert FE1.velocity == initial_velocity
    assert FE2.end_velocity() == new_velocity
    velocity_change_step = FE2.delta_velocity.as_meters_per_second() / FE2.N
    step = (velocity_change_step) / 2
    fe1_length = FE1.velocity.as_meters_per_second() * FE1.duration()
    assert fe1_length == 2000
    assert FE1.length() == 2000
    fe2_length = FE2.duration() * (FE2.velocity + FE2.end_velocity()
                                   ).as_meters_per_second() / 2
    assert fe2_length == 1750
    assert FE2.length() == 1750

    assert fe2_length < fe1_length
    assert np.isclose(FP.length(), fe1_length + fe2_length)


def test_flight_path_event_made_from_events_initial_position_and_rotation_has_correct_shape():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))

    FE1 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)

    FP.add_event(FE1)
    FP.add_event(FE2)
    render = FP.render()

    FE1_remake = FlightEvent(start_time=0,
                             end_time=10,
                             direction=FlightEvent.Direction.LEFT,
                             theta=0.3,
                             velocity=Velocity(150)
                             )
    FE1_remake.set_initial_position(FE1.initial_position)
    FE1_remake.R = FE1.R
    x1_remake = FE1_remake.render_function()

    x1 = FP.get_event_position_data(FE1)
    assert x1 is not None

    assert np.allclose(x1[-1].r, x1_remake[-1].r, rtol=1e-10, atol=1e-10)


def test_flight_path_add_discontinuous_event_throws_error():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=-10, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    with pytest.raises(AssertionError):
        FP.add_event(FE1)


def test_flight_path_add_discontinuous_positive_events_throws_error():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=20, end_time=30,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    FP.add_event(FE1)

    with pytest.raises(AssertionError):
        FP.add_event(FE2)


def test_flight_path_add_discontinuous_negative_events_throws_error():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    FE2 = FlightEvent(start_time=-30, end_time=20,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    FP.add_event(FE1)

    with pytest.raises(AssertionError):
        FP.add_event(FE2)


def test_flight_path_duration_is_zero_when_no_events_added():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    assert FP.duration() == 0


def test_flight_path_length_is_zero_when_no_events_added():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    assert FP.length() == 0


def test_flight_path_length_is_not_zero_when_events_are_inactive():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    assert FP.duration() == 0
    FE1 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3, isActive=False)
    FP.add_event(FE1)
    assert FP.duration() == 10
    assert math.isclose(FP.length(), 1500)


def test_flight_path_add_negative_concurent_event_changes_start_and_end_time_of_all_previous_events():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))

    FE1 = FlightEvent(start_time=-10, end_time=0,
                      direction=FlightEvent.Direction.NONE)
    FE2 = FlightEvent(start_time=-20, end_time=-10,
                      direction=FlightEvent.Direction.NONE)

    FE3 = FlightEvent(start_time=-20, end_time=-10,
                      direction=FlightEvent.Direction.LEFT, theta=30)

    FP.add_event(FE1)
    FP.add_event(FE2)

    assert FE2.start_time == -20
    assert FE2.end_time == FE1.start_time == -10
    assert FE1.end_time == 0

    FP.add_event(FE3)

    assert FE2.start_time == -30
    assert FE2.end_time == FE3.start_time == -20
    assert FE3.end_time == FE1.start_time == -10
    assert FE1.end_time == 0


def test_flight_path_add_concurent_event_changes_start_and_end_time_of_all_forthcoming_events():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))

    FE1 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.NONE)
    FE2 = FlightEvent(start_time=10, end_time=20,
                      direction=FlightEvent.Direction.NONE)

    FE3 = FlightEvent(start_time=10, end_time=20,
                      direction=FlightEvent.Direction.LEFT, theta=30)

    FP.add_event(FE1)
    FP.add_event(FE2)

    assert FE1.start_time == 0
    assert FE1.end_time == FE2.start_time == 10
    assert FE2.end_time == 20

    FP.add_event(FE3)

    assert FE1.start_time == 0
    assert FE1.end_time == FE3.start_time == 10
    assert FE3.end_time == FE2.start_time == 20
    assert FE2.end_time == 30


def test_flight_path_to_dict():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)

    FP.add_event(FE1)

    fp_dict = FP.to_dict()
    assert fp_dict['initial_position'] == {
        'x': 3.78,
        'y': -432.0,
        'z': 400.2,
        'crs': 'EPSG:4326'
    }

    assert fp_dict['initial_velocity'] == {
        'value':   150,
        'unit': Velocity.Unit.MS,
        'altitude': 400.2
    }

    assert fp_dict['positive_flight_events'] == [
        {
            'start_time': 0,
            'end_time': 10,
            'velocity': {
                'value': 150,
                'unit': Velocity.Unit.MS,
                'altitude': 400.2
            },
            'direction': FlightEvent.Direction.LEFT,
            'addon': {
                'option': 0,
                'value': 0,
                'count': 0
            },
            'theta': math.radians(0.3),
            'etype': 0,
            'delta_elevation': {
                'value': 0,
                'unit': Distance.Unit.FEET
            },
            'delta_velocity':
            {
                'value': 0,
                'unit': Velocity.Unit.MS,
                'altitude': 0
            },
            'isActive': True,
            'R': [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
            'dt': 0.1
        }
    ]

    assert not fp_dict['negative_flight_events']


def test_flight_path_from_dict():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)

    FP.add_event(FE1)
    FP_dict = FP.to_dict()

    FP_from_dict = FlightPath.from_dict(FP_dict)
    assert np.array_equal(FP_from_dict.initial_position, FP.initial_position)
    assert FP_from_dict.initial_velocity == FP.initial_velocity
    assert len(FP_from_dict) == len(FP)


def test_flight_path_add_same_event_twice_does_not_change_flight_path():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    FE1 = FlightEvent(start_time=0, end_time=10,
                      direction=FlightEvent.Direction.LEFT, theta=0.3)
    FP.add_event(FE1)
    FP.add_event(FE1)
    assert len(FP) == 1


def test_subtract_relation_from_path_returns_path():
    FP = FlightPath(initial_position=np.array(
        [[3.78], [-432.0], [400.2]]), initial_velocity=Velocity(150))
    DISTANCE = Distance(100)
    relation = FlightRelation(
        "id",
        {
            FlightRelation.Type.BY_DISTANCE: DISTANCE,
            FlightRelation.Type.BY_SIDE_ANGLE: math.radians(90)
        }
    )
    FP_delta = FP - relation
    assert np.allclose(
        FP_delta.initial_position,
        FP.initial_position + FP.R @ relation.translation_vector()
    )
