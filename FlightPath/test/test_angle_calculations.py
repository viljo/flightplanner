# pylint: disable=missing-module-docstring
import numpy as np
from FlightPath import FlightPath, FlightEvent
from Units import Velocity

def test_straight_flight_no_heading():
    """
    Test the straight flight path with no heading.
    """
    start_time = 0
    end_time = 100
    initial_position = np.array([[0], [0], [0]])
    direction = FlightEvent.Direction.NONE
    inclination = 0
    addon = FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE, 1, 1)
    flight_path = FlightPath(initial_position, Velocity(100), inclination)
    flight_path.add_event(
        FlightEvent(
            start_time=start_time,
            end_time=end_time,
            velocity=Velocity(100),
            direction=direction,
            addon=addon
            )
        )

    path = flight_path.get_path()
    assert len(path) == 1
    x, _ = flight_path.render()[-1]
    assert np.allclose(x[0], np.array([[0], [0], [0]]))
