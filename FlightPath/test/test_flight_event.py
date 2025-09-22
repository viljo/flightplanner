# pylint: disable=missing-function-docstring
# pylint: disable=missing-module-docstring
import numpy as np
import Units
import pytest
from Units.Distance import Distance
from qgis.core import QgsPoint
from FlightPath.FlightEvent import FlightEvent
from FlightPath.curve_calculations import rotationMatrix

from Units import Velocity

from Units.Rotation import rotation_around_z_degrees


def test_velocity_equal_to_zero():
    FE_default_v = FlightEvent(start_time=0, end_time=10)
    FE_scalar_v = FlightEvent(start_time=0, end_time=10, velocity=Velocity(0))

    assert FE_default_v.velocity.is_zero()
    assert FE_scalar_v.velocity == 0


def test_flight_event_as_geometry_distance():
    velocity = Velocity(150)
    FE = FlightEvent(start_time=0, end_time=10, velocity=velocity)

    distance = FE.length()
    expected_distance = velocity.as_meters_per_second()*FE.duration()

    assert distance == expected_distance


def test_straight_climb():
    # Test climbing flight
    start_time = 0
    end_time = 100
    velocity = 100  # m/s
    initial_position = np.array([[0], [0], [0]])
    target_elevation = Distance(10000, Distance.Unit.M)  # meters

    fe = FlightEvent(start_time,
                     end_time,
                     Velocity(velocity),
                     FlightEvent.Direction.UP,
                     delta_elevation=target_elevation
                     )
    fe.set_initial_position(initial_position)

    x, _ = fe.render_function()

    # Check start and end elevations
    assert x[2, 0] == 0
    assert np.isclose(x[2, -1], target_elevation.as_meters())

    # Check constant climb rate
    climb_rates = np.diff(x[2, :]) / fe.dt
    assert np.allclose(climb_rates, climb_rates[0], rtol=1e-5)
    assert x[2, -1] == target_elevation


def test_straight_descent():
    # Test descending flight
    start_time = 0
    end_time = 50
    velocity = 100  # m/s
    initial_position = np.array([[0], [0], [5000]])
    target_elevation = 0  # meters

    fe = FlightEvent(start_time,
                     end_time,
                     Velocity(velocity),
                     FlightEvent.Direction.DOWN,
                     delta_elevation=Distance(
                         target_elevation - initial_position[2, 0], Distance.Unit.M)
                     )
    fe.set_initial_position(initial_position)

    x, _ = fe.render_function()

    # Check start and end elevations
    assert x[2, 0] == 5000
    assert x[2, -1] == target_elevation

    # Check constant descent rate
    descent_rates = np.diff(x[2, :]) / fe.dt
    assert np.allclose(descent_rates, descent_rates[0], rtol=1e-5)


def test_flight_event_initialization():
    start_time = 0
    end_time = 100
    velocity = 50
    direction = FlightEvent.Direction.NONE
    turntype = FlightEvent.TurnType.BANK
    addon = FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE, 1, 1)

    event = FlightEvent(start_time, end_time,
                        Velocity(velocity), direction, turntype, addon)

    assert event.start_time == start_time
    assert event.end_time == end_time
    assert event.velocity.as_vector()[0, 0] == velocity
    assert event.direction == direction
    assert event.addon == addon


def test_flight_event_negative_velocity_is_valid():
    _ = FlightEvent(0, 100, Velocity(-50))


def test_flight_event_duration():
    event = FlightEvent(10, 20, Velocity(50))
    assert event.duration() == 10


def test_flight_event_direction_left():
    event = FlightEvent(0, 100, Velocity(
        50), FlightEvent.Direction.LEFT, FlightEvent.TurnType.BANK, theta=np.radians(10))
    assert event.direction == FlightEvent.Direction.LEFT


def test_flight_event_direction_right():
    event = FlightEvent(0, 100, Velocity(
        50), FlightEvent.Direction.RIGHT, FlightEvent.TurnType.BANK, theta=np.radians(10))
    assert event.direction == FlightEvent.Direction.RIGHT


def test_flight_event_right_turn():
    velocity = 150
    theta = np.radians(30)
    duration = 10
    FE = FlightEvent(start_time=0,
                     end_time=10,
                     velocity=Velocity(velocity),
                     direction=FlightEvent.Direction.RIGHT,
                     turntype=FlightEvent.TurnType.BANK,
                     theta=theta
                     )
    FE.set_initial_position(np.zeros((3, 1)))
    x, R = FE.render_function()

    # Check start and end positions
    assert np.allclose(x[:, 0], np.zeros(3))

    # Validate rotation matrix
    g = 9.81
    r = velocity**2/(g*np.tan(FE.theta))
    omega = g*np.tan(theta)/velocity
    delta_phi = omega * duration  # Negative for right turn
    expected_R = rotationMatrix(-delta_phi)
    assert np.allclose(R, expected_R)
    expected_pos = [
        r*np.sin(omega * duration),
        -r*(1-np.cos(omega * duration)),
        0
    ]
    final_pos = x[:, -1]
    assert np.allclose(final_pos, expected_pos)


def test_flight_event_left_turn():
    velocity = 150
    FE = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(velocity),
        direction=FlightEvent.Direction.LEFT,
        turntype=FlightEvent.TurnType.BANK,
        theta=np.radians(45)
    )
    FE.set_initial_position(np.zeros((3, 1)))
    x, R = FE.render_function()

    # Validate rotation matrix
    g = 9.81
    r = velocity**2/(g*np.tan(FE.theta))
    omega = g*np.tan(FE.theta)/velocity
    delta_phi = omega * FE.duration()  # Positive for left turn
    expected_R = rotationMatrix(delta_phi)
    assert np.allclose(R, expected_R)

    final_pos = x[:, -1]
    expected_pos = FE.initial_position + [
        r*np.sin(delta_phi),
        r*(1-np.cos(delta_phi)),
        0
    ]
    assert np.allclose(final_pos, expected_pos)


def test_flight_event_course_change():
    velocity = 100
    for course_change in range(45, 360, 45):
        if course_change >= 90:
            end_time = 200
        else:
            end_time = 100
        FE = FlightEvent(
            start_time=0,
            end_time=end_time,
            velocity=Velocity(velocity),
            direction=FlightEvent.Direction.LEFT,
            turntype=FlightEvent.TurnType.COURSE,
            theta=np.radians(course_change)
        )
        FE.set_initial_position(np.zeros((3, 1)))
        FE.get_theta()
        _, R = FE.render_function()

        # Validate rotation matrix
        expected_R = rotationMatrix(np.radians(course_change))
        assert np.allclose(R, expected_R)


def test_flight_event_course_change_in_negative_domain():
    velocity = 100
    for course_change in range(45, 360, 45):
        FE = FlightEvent(
            start_time=-100,
            end_time=0,
            velocity=Velocity(velocity),
            direction=FlightEvent.Direction.LEFT,
            turntype=FlightEvent.TurnType.COURSE,
            theta=np.radians(course_change)
        )
        FE.set_initial_position(np.zeros((3, 1)))
        FE.get_theta()
        _, R = FE.render_function()

        # Validate rotation matrix
        expected_R = rotationMatrix(np.radians(course_change))
        assert np.allclose(R, expected_R)


def test_flight_event_turn_rotation():
    FE = FlightEvent(start_time=0, end_time=10, velocity=Velocity(
        150), direction=FlightEvent.Direction.RIGHT, turntype=FlightEvent.TurnType.BANK, theta=np.radians(30))
    FE.set_initial_position(np.zeros((3, 1)))
    _, R = FE.render_function()

    # Check final rotation matrix is orthogonal
    assert np.allclose(R @ R.T, np.eye(3), rtol=1e-10)


def test_event_line_with_elevation_change_is_shorter_on_the_x_y_plane():
    # Test a flight event with an elevation change
    start_time = 0
    end_time = 10
    velocity = Velocity(50)
    initial_position = np.array([[0], [0], [0]])
    target_elevation = Distance(100, Distance.Unit.M)
    delta_elevation = target_elevation - initial_position[2, 0]
    event = FlightEvent(start_time, end_time, velocity)
    event.set_initial_position(initial_position)
    x, _ = event.render_function()
    # Check start and end elevations
    assert x[2, 0] == 0
    assert x[2, -1] == 0

    event2 = FlightEvent(start_time,
                         end_time,
                         velocity,
                         direction=FlightEvent.Direction.UP,
                         delta_elevation=delta_elevation
                         )

    x2, _ = event2.render_function()
    # Check start and end elevations
    assert x2[2, 0] == 0
    assert x2[2, -1] == target_elevation.as_meters()

    # Check that the event with elevation change is shorter on the x-y plane
    assert np.linalg.norm(x[:2, -1] - x2[:2, -1]
                          ) < np.linalg.norm(x[:2, -1] - x[:2, 0])

    event_length_3D = event.as_linestring().length3D()
    event_length2_3D = event2.as_linestring().length3D()
    assert event_length_3D == event_length2_3D

    event_length = event.as_linestring().length()
    event_length2 = event2.as_linestring().length()

    assert event_length2 < event_length


def test_straight_flight_no_heading_or_elevation_change():
    # Test a flight event with no heading or elevation change
    start_time = 0
    end_time = 10
    velocity = Velocity(50)
    event = FlightEvent(start_time, end_time, velocity)
    line = event.as_linestring()
    length2d = line.length()
    length3d = line.length3D()

    end_pos = line.endPoint()
    assert end_pos == QgsPoint(500, 0, 0)

    assert length2d == length3d
    assert length2d == 500


def test_flight_path_to_dict():
    start_time = 0
    end_time = 10
    velocity = Velocity(50)
    direction = FlightEvent.Direction.NONE
    turntype = FlightEvent.TurnType.NONE
    addon = FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE, 1, 1)
    event = FlightEvent(start_time, end_time, velocity,
                        direction, turntype, addon)
    event_dict = event.to_dict()
    assert event_dict == {
        'start_time': 0,
        'end_time': 10,
        'velocity': {
            'value': 50,
            'unit': str(Units.Velocity.Unit.MS),
            'context': {}
        },
        'delta_velocity': {
            'value': 0,
            'unit': str(Units.Velocity.Unit.MS),
            'context': {}
        },
        'R':  [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
        'delta_elevation': {
            'value': 0,
            'unit': str(Distance.Unit.M),
            'context': {}
        },
        'direction': FlightEvent.Direction.NONE,
        'turntype': FlightEvent.TurnType.NONE,
        'addon': {'option': FlightEvent.AddOn.Option.NONE, 'value': 1, 'count': 1},
        'theta': 0,
        'isActive': True,
        'etype': FlightEvent.Type.BY_DURATION,
        'dt': FlightEvent.DEFAULT_DT
    }


def test_flight_path_from_dict():
    data = {
        'start_time': 0,
        'end_time': 10,
        'velocity': {
            'value': 50,
            'unit': Units.Velocity.Unit.MACH,
            'context': {"altitude_m": 2000}

        },
        'delta_velocity': {
            'value': 0,
            'unit': Units.Velocity.Unit.MS,
        },
        'R': [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
        'delta_elevation': {
            'value': 100,
            'unit': Distance.Unit.M,
        },
        'direction': FlightEvent.Direction.NONE,
        'turntype': FlightEvent.TurnType.NONE,
        'addon': {'option': FlightEvent.AddOn.Option.NONE, 'value': 1, 'count': 1},
        'theta': 0,
        'isActive': True,
        'etype': FlightEvent.Type.BY_DURATION,
        'dt': FlightEvent.DEFAULT_DT
    }
    event = FlightEvent.from_dict(data)
    assert event.start_time == 0
    assert event.end_time == 10
    assert event.addon.option == FlightEvent.AddOn.Option.NONE
    assert event.addon.value == 1
    assert event.addon.count == 1
    assert event.velocity == Velocity(
        50, Velocity.Unit.MACH, {"altitude_m": 2000})
    assert event.direction == FlightEvent.Direction.NONE
    assert event.turntype == FlightEvent.TurnType.NONE
    assert event.delta_elevation == Distance(100, Distance.Unit.M)
    assert event.theta == 0
    assert event.isActive == True
    assert event.etype == FlightEvent.Type.BY_DURATION
    assert event.dt == FlightEvent.DEFAULT_DT


def test_straight_positive_delta_velocity():
    # Test a flight event with no heading or elevation change
    start_time = 0
    end_time = 10
    velocity = Velocity(50)
    delta_velocity = Velocity(10)
    event = FlightEvent(start_time, end_time, velocity,
                        delta_velocity=delta_velocity)
    line = event.as_linestring()
    length2d = line.length()
    length3d = line.length3D()

    end_pos = line.endPoint()
    assert end_pos == QgsPoint(550, 0, 0)

    assert length2d == length3d
    assert np.isclose(length2d, 550)


def test_straight_negative_delta_velocity():
    # Test a flight event with no heading or elevation change
    start_time = 0
    end_time = 10
    velocity = Velocity(50)
    delta_velocity = Velocity(-10)
    event = FlightEvent(start_time, end_time, velocity,
                        delta_velocity=delta_velocity)
    line = event.as_linestring()
    length2d = line.length()
    length3d = line.length3D()

    end_pos = line.endPoint()
    assert end_pos == QgsPoint(450, 0, 0)

    assert length2d == length3d
    assert np.isclose(length2d, 450)


def test_flight_event_load_factor_straight_flight():
    start_time = 0
    end_time = 10
    velocity = Velocity(150)
    event = FlightEvent(start_time, end_time, velocity)
    expected_load_factor = np.array([[0], [0], [1]])

    assert np.allclose(event.load_factor(), expected_load_factor)


def test_flight_event_load_factor_left_banked_turn():
    theta = np.radians(45)
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        turntype=FlightEvent.TurnType.BANK,
        theta=theta
    )
    expected_load_factor = np.array([[0], [0], [1/np.cos(event.theta)]])

    assert np.shape(expected_load_factor) == np.shape(event.load_factor())
    assert np.allclose(event.load_factor(), expected_load_factor)


def test_flight_event_load_factor_right_banked_turn():
    theta = np.radians(45)
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        turntype=FlightEvent.TurnType.BANK,
        theta=theta
    )
    expected_load_factor = np.array([[0], [0], [1/np.cos(event.theta)]])

    assert np.shape(expected_load_factor) == np.shape(event.load_factor())
    assert np.allclose(event.load_factor(), expected_load_factor)


def test_flight_event_T_is_constructed():
    theta = np.radians(45)
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        turntype=FlightEvent.TurnType.BANK,
        theta=theta
    )

    expected_T = np.linspace(event.start_time, event.end_time, event.N)

    assert np.allclose(event.T, expected_T)
    assert event.T[0] == event.start_time
    assert event.T[-1] == event.end_time


def test_flight_event_R_is_constructed():
    theta = np.radians(45)
    R = rotationMatrix(0.4)
    assert R.shape == (3, 3)
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        turntype=FlightEvent.TurnType.BANK,
        theta=theta,
        R=R
    )

    assert event.R.shape == (event.N, 3, 3)
    assert np.allclose(event.R[0, :, :], R)

    for i in range(1, event.N):
        assert np.allclose(event.R[i, :, :], np.eye(3))

    final_rotation = event.get_final_rotation()
    assert np.allclose(final_rotation, np.eye(3))


def test_flight_event_setR_sets_all_subsequent_R():
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        turntype=FlightEvent.TurnType.BANK,
        theta=np.radians(45)
    )
    for i in range(0, event.N):
        assert np.allclose(event.R[i, :, :], np.eye(3))
    # Set R across the whole event
    R = rotationMatrix(0.6)
    event.set_R(R)

    for i in range(0, event.N):
        assert np.allclose(event.R[i, :, :], R)

    final_rotation = FlightEvent.get_final_rotation(event)
    assert np.allclose(final_rotation, R)


def test_flight_event_get_final_rotation_returns_expected_R():
    theta = np.radians(45)
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.NONE,
        turntype=FlightEvent.TurnType.BANK,
        theta=theta
    )

    # Set R across the whole
    delta_jaw = np.radians(30)
    event.set_R_by_delta_course(delta_jaw)

    delta_jaw_per_dt = delta_jaw/(event.N-1)
    dj = 0
    for i in range(0, event.N):
        expected_R = rotationMatrix(dj)
        assert np.allclose(event.R[i, :, :], expected_R)
        dj += delta_jaw_per_dt

    expected_final_rotation = rotationMatrix(delta_jaw)
    final_rotation = FlightEvent.get_final_rotation(event)
    assert np.allclose(final_rotation, expected_final_rotation)


def test_flight_event_T_finds_correct_index():
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.NONE,
    )
    for t in event.T:
        found_index = np.where(abs(event.T-t) < 1E-10)
        assert event.T[found_index] == t


def test_flight_event_get_R_at_t_returns_expected_R():
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.NONE,
    )

    # Set R across the whole event
    angle = 30  # degrees
    delta_jaw = np.radians(angle)
    event.set_R_by_delta_course(delta_jaw)
    time = 5

    expected_final_rotation = rotationMatrix(delta_jaw/2)
    rotation = event.get_R_at_t(time)
    assert rotation is not None
    assert np.allclose(rotation, expected_final_rotation)

    # Assert that the angle of the rotartion can be retrived
    assert rotation.shape == (3, 3)
    angle_from_R = rotation_around_z_degrees(rotation)
    assert np.allclose(angle_from_R, angle/2)


def test_flight_event_get_R_by_t_when_t_is_outside_of_domain():
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.NONE,
    )
    # Pick a time outside of event
    time = 15

    rotation = event.get_R_at_t(time)
    assert rotation is None


def test_flight_event_get_R_by_t_when_t_is_beween_steps():
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.NONE,
    )
    # Pick a time and disurb
    time = event.T[int(0.5*len(event.T))] + 0.2*event.dt

    rotation = event.get_R_at_t(time)
    assert rotation is None


def test_flight_event_render_sets_R_right_turn():
    theta = np.radians(30)
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.RIGHT,
        turntype=FlightEvent.TurnType.BANK,
        theta=theta
    )
    # Run render
    _, R = event.render_function()
    # Expected results
    g = 9.81
    delta_jaw_from_turn = (g*np.tan(abs(event.theta)) /
                           event.velocity.as_meters_per_second())*event.duration()
    delta_jaw_per_dt = -delta_jaw_from_turn/(event.N-1)
    # Loop variables
    dj = 0
    t = event.start_time
    for i in range(0, event.N):
        expected_R = rotationMatrix(dj)
        assert np.allclose(event.R[i, :, :], expected_R)
        dj += delta_jaw_per_dt

        # Test by get_R_at_t
        another_expected_R = event.get_R_at_t(t)
        assert np.allclose(event.R[i, :, :], another_expected_R)
        t += event.dt

    # Check output R from render
    assert np.allclose(R, event.R[-1, :, :])


def test_flight_event_render_sets_R_left_turn():
    theta = np.radians(30)
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        turntype=FlightEvent.TurnType.BANK,
        theta=theta
    )
    # Run render
    _, R = event.render_function()
    # Expected results
    g = 9.81
    delta_jaw_from_turn = (g*np.tan(abs(event.theta)) /
                           event.velocity.as_meters_per_second())*event.duration()
    delta_jaw_per_dt = delta_jaw_from_turn/(event.N-1)
    # Loop variables
    dj = 0
    t = event.start_time
    for i in range(0, event.N):
        expected_R = rotationMatrix(dj)
        assert np.allclose(event.R[i, :, :], expected_R)
        dj += delta_jaw_per_dt

        # Test by get_R_at_t
        another_expected_R = event.get_R_at_t(t)
        assert np.allclose(event.R[i, :, :], another_expected_R)
        t += event.dt

    # Check output R from render
    assert np.allclose(R, event.R[-1, :, :])


def test_flight_event_render_sets_R_left_turn_negative_event():
    theta = np.radians(30)
    event = FlightEvent(
        start_time=-10,
        end_time=0,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        turntype=FlightEvent.TurnType.BANK,
        theta=theta
    )
    # Run render
    _, R = event.render_function()
    # Expected results
    g = 9.81
    delta_jaw_from_turn = (g*np.tan(abs(event.theta)) /
                           event.velocity.as_meters_per_second())*event.duration()
    delta_jaw_per_dt = delta_jaw_from_turn/(event.N-1)
    # Loop variables
    dj = 0
    t = event.start_time
    for i in range(0, event.N):
        expected_R = rotationMatrix(dj)
        assert np.allclose(event.R[i, :, :], expected_R)
        dj += delta_jaw_per_dt

        # Test by get_R_at_t
        another_expected_R = event.get_R_at_t(t)
        assert np.allclose(event.R[i, :, :], another_expected_R)
        t += event.dt

    # Check output R from render
    assert np.allclose(R, event.R[-1, :, :])


def test_flight_event_set_rotation_by_delta_course():
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.RIGHT,
        turntype=FlightEvent.TurnType.COURSE,
        theta=np.radians(30)
    )
    delta_course = np.radians(90)
    event.set_R_by_delta_course(delta_course)

    delta_course_per_dt = delta_course/(event.N-1)
    dc = 0
    for i in range(0, event.N):
        assert np.allclose(event.R[i, :, :], rotationMatrix(dc))
        dc += delta_course_per_dt

    dc -= delta_course_per_dt  # Remove last update
    assert dc - delta_course < 1E-10


def test_flight_event_set_end_time():
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.RIGHT,
        turntype=FlightEvent.TurnType.COURSE,
        theta=np.radians(30)
    )
    event.set_time(0, 20)
    assert event.end_time == 20
    assert event.N == (event.end_time-event.start_time)/event.dt+1
    assert event.T.shape == (event.N,)
    assert np.allclose(event.T, np.linspace(0, 20, event.N))
    assert np.allclose(event.P, np.zeros((3, event.N)))
    assert np.allclose(event.V, np.zeros((3, event.N)))
    assert np.allclose(event.A, np.zeros((3, event.N)))

    with pytest.raises(AssertionError, match="Start and end time must not be the same."):
        event.set_time(0, 0)

    with pytest.raises(AssertionError, match="Start time must be less than end time."):
        event.set_time(10, 5)
