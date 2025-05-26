# pylint: disable=missing-function-docstring
# pylint: disable=missing-module-docstring
import numpy as np
import Units
from Units.Distance import Distance
from qgis.core import QgsPoint
from FlightPath.FlightEvent import FlightEvent
from FlightPath.curve_calculations import rotationMatrix

from Units import Velocity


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
    target_elevation = Distance(10000, Distance.Unit.METERS)  # meters

    fe = FlightEvent(start_time,
                     end_time,
                     Velocity(velocity),
                     FlightEvent.Direction.UP,
                     delta_elevation=target_elevation
                     )
    fe.set_initial_position(initial_position)

    x = fe.render_function()

    # Check start and end elevations
    assert x.p[0][2] == 0
    assert np.isclose(x.p[-1][2], target_elevation.as_meters())

    # # Check constant climb rate
    # climb_rates = np.diff(x[2, :]) / fe.dt
    # assert np.allclose(climb_rates, climb_rates[0], rtol=1e-5)
    # assert x[2, -1] == target_elevation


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
                         target_elevation - initial_position[2, 0], Distance.Unit.METERS)
                     )
    fe.set_initial_position(initial_position)

    x = fe.render_function()

    # Check start and end elevations
    assert x[0].p[2, 0] == 5000
    assert x[-1].p[2, 0] == target_elevation

    # Check constant descent rate
    # descent_rates = np.diff(x[2, :]) / fe.dt
    # assert np.allclose(descent_rates, descent_rates[0], rtol=1e-5)


def test_flight_event_initialization():
    start_time = 0
    end_time = 100
    velocity = 50
    direction = FlightEvent.Direction.NONE
    addon = FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE, 1, 1)

    event = FlightEvent(start_time, end_time,
                        Velocity(velocity), direction, addon)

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
        50), FlightEvent.Direction.LEFT, theta=10)
    assert event.direction == FlightEvent.Direction.LEFT


def test_flight_event_direction_right():
    event = FlightEvent(0, 100, Velocity(
        50), FlightEvent.Direction.RIGHT, theta=10)
    assert event.direction == FlightEvent.Direction.RIGHT


def test_flight_event_right_turn():
    velocity = 150
    theta = 30
    duration = 10
    FE = FlightEvent(start_time=0,
                     end_time=10,
                     velocity=Velocity(velocity),
                     direction=FlightEvent.Direction.RIGHT,
                     theta=theta
                     )
    FE.set_initial_position(np.zeros((3, 1)))
    x = FE.render_function()

    # Check start and end positions
    assert np.allclose(x[0].p, np.zeros(3))

    # Validate rotation matrix
    theta = np.radians(theta)
    g = 9.81
    r = velocity**2/(g*np.tan(theta))
    omega = g*np.tan(theta)/velocity
    delta_phi = -omega * duration  # Negative for right turn
    expected_R = rotationMatrix(delta_phi)
    end_view = x[-1]
    assert np.allclose(end_view.r, expected_R, rtol=1e-10)
    expected_pos = np.array(
        [
            [r*np.sin(omega * duration)],
            [-r*(1-np.cos(omega * duration))],
            [0]
        ]
    )
    final_pos = end_view.p
    assert np.allclose(final_pos, expected_pos)


def test_flight_event_left_turn():
    velocity = 150
    FE = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(velocity),
        direction=FlightEvent.Direction.LEFT,
        theta=np.radians(45)
    )
    FE.set_initial_position(np.zeros((3, 1)))
    x = FE.render_function()

    # Validate rotation matrix
    g = 9.81
    r = velocity**2/(g*np.tan(FE.theta))
    omega = g*np.tan(FE.theta)/velocity
    delta_phi = omega * FE.duration()  # Positive for left turn
    expected_R = FE.R@rotationMatrix(delta_phi)

    end_view = x[-1]

    assert np.allclose(end_view.r, expected_R)

    final_pos = end_view.p
    expected_pos = FE.initial_position + np.array([
        [r*np.sin(delta_phi)],
        [r*(1-np.cos(delta_phi))],
        [0]
    ])
    assert np.allclose(final_pos, expected_pos)


def test_flight_event_turn_rotation():
    FE = FlightEvent(start_time=0, end_time=10, velocity=Velocity(
        150), direction=FlightEvent.Direction.RIGHT, theta=30)
    FE.set_initial_position(np.zeros((3, 1)))
    x = FE.render_function()

    R = x[-1].r
    # Check final rotation matrix is orthogonal
    assert np.allclose(R @ R.T, np.eye(3), rtol=1e-10)


def test_event_line_with_elevation_change_is_shorter_on_the_x_y_plane():
    # Test a flight event with an elevation change
    start_time = 0
    end_time = 10
    velocity = Velocity(50)
    initial_position = np.array([[0], [0], [0]])
    target_elevation = Distance(100, Distance.Unit.METERS)
    delta_elevation = target_elevation - initial_position[2, 0]
    event = FlightEvent(start_time, end_time, velocity)
    event.set_initial_position(initial_position)
    x = event.render_function()
    # Check start and end elevations
    assert np.allclose(x[0].p, np.zeros((3, 1)))

    event2 = FlightEvent(start_time,
                         end_time,
                         velocity,
                         direction=FlightEvent.Direction.UP,
                         delta_elevation=delta_elevation
                         )

    x2 = event2.render_function()

    # Check start and end elevations
    assert x2[0].p[2] == 0
    assert x2[-1].p[2] == target_elevation.as_meters()

    # Check that the event with elevation change is shorter on the x-y plane
    # assert np.linalg.norm(
    #     x.p[2] - x2.p[2]) < np.linalg.norm(x[-1].p[2] - x2[0].p[2])

    event_line = event.as_linestring()
    event_line2 = event2.as_linestring()

    event_length_3D = event_line.length3D()
    event_length2_3D = event_line2.length3D()
    assert np.isclose(event_length_3D, event_length2_3D)

    event_length = event_line.length()
    event_length2 = event_line2.length()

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
    addon = FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE, 1, 1)
    event = FlightEvent(start_time, end_time, velocity, direction, addon)
    event_dict = event.to_dict()
    assert event_dict == {
        'start_time': 0,
        'end_time': 10,
        'velocity': {
            'value': 50,
            'unit': Units.Velocity.Unit.MS,
            'altitude': 0
        },
        'delta_velocity': {
            'value': 0,
            'unit': Units.Velocity.Unit.MS,
            'altitude': 0
        },
        'R':  [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
        'delta_elevation': {
            'value': 0,
            'unit': Distance.Unit.FEET,
        },
        'direction': FlightEvent.Direction.NONE,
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
            'unit': Units.Velocity.Unit.MS,
            'altitude': 0
        },
        'delta_velocity': {
            'value': 0,
            'unit': Units.Velocity.Unit.MS,
            'altitude': 0
        },
        'R': [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
        'delta_elevation': {
            'value': 100,
            'unit': Distance.Unit.METERS,
        },
        'direction': FlightEvent.Direction.NONE,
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
    assert event.velocity == Velocity(50)
    assert event.direction == FlightEvent.Direction.NONE
    assert event.delta_elevation == Distance(100, Distance.Unit.METERS)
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
    assert length2d == 550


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
    assert length2d == 450


def test_flight_event_load_factor_straight_flight():
    start_time = 0
    end_time = 10
    velocity = Velocity(150)
    event = FlightEvent(start_time, end_time, velocity)
    expected_load_factor = np.array([[0], [0], [1]])

    assert np.allclose(event.load_factor(), expected_load_factor)


def test_flight_event_load_factor_left_banked_turn():
    theta = 45
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        theta=theta
    )
    expected_load_factor = np.array([[0], [0], [1/np.cos(event.theta)]])

    assert np.shape(expected_load_factor) == np.shape(event.load_factor())
    assert np.allclose(event.load_factor(), expected_load_factor)


def test_flight_event_load_factor_right_banked_turn():
    theta = 45
    event = FlightEvent(
        start_time=0,
        end_time=10,
        velocity=Velocity(150),
        direction=FlightEvent.Direction.LEFT,
        theta=theta
    )
    expected_load_factor = np.array([[0], [0], [1/np.cos(event.theta)]])

    assert np.shape(expected_load_factor) == np.shape(event.load_factor())
    assert np.allclose(event.load_factor(), expected_load_factor)
