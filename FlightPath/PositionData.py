from dataclasses import dataclass
import numpy as np
from FlightPath.PositionParameters import PositionParameters
from Units.Velocity import Velocity
from FlightPath.FlightEvent import FlightEvent


@dataclass(frozen=True)
class PositionData():
    positions: list[PositionParameters]

    @classmethod
    def from_numpy(cls,
                   positions: list[np.ndarray],
                   rotations: list[np.ndarray],
                   accelerations: list[np.ndarray],
                   velocities: list[Velocity]
                   ):
        pdata = []
        assert len(positions) > 0
        assert len(positions) == len(rotations) == len(
            accelerations) == len(velocities)
        for p in zip(positions, rotations, accelerations, velocities):
            pdata.append(p)
        return PositionData(pdata)

    @classmethod
    def from_FlightEvents(cls, initial_position: np.ndarray,
                          initial_rotation: np.ndarray,
                          positive_events: list[FlightEvent],
                          negative_events: list[FlightEvent]
                          ):
        pdata = []

        previous_event_last_position = initial_position
        previous_event_rotation = initial_position

        # The negative flight events are rendered from (0,0,0) with no inital rotataion so that the rotation
        # can be applied after moving the endpoint of the curve to (0,0,0). The initail point is then added to
        # translate the curve
        for event in negative_events:
            # Render all the events at (0,0) with no initial rotation
            event.set_initial_position(np.zeros((3, 1)))
            event.R = np.eye(3)
            x, Rs, a, v = event.render_function()
            # Update R
            R = np.transpose(Rs[-1])@previous_event_rotation
            for i in range(x.shape[1]):
                # Subtract last postition from the vector
                x[:, i] = x[:, i] - x[:, -1]
                # Apply rotation
                x[:, i] = R@x[:, i]
                # Add initial position
                x[:, i] = x[:, i] + previous_event_last_position.reshape((3,))

            # Update initial position and rotation of the event
            event.set_initial_position(x[:, 0].reshape((3, 1)))
            event.R = R
            # Add to list
            pdata.insert(
                0, (x, previous_event_rotation, a, v))
            # Update variables for next loop
            previous_event_last_position = x[:, 0].reshape((3, 1))
            previous_event_rotation = R

        # Update variables for
        previous_event_last_position = initial_position
        previous_event_rotation = initial_rotation
        # For the positive events, the rotation can be applied and kept track of during rendering
        for event in positive_events:
            # Set initial conditions and render
            event.set_initial_position(previous_event_last_position)
            event.R = previous_event_rotation
            x, R, a, v = event.render_function()
            # Update variables
            previous_event_rotation = R
            previous_event_last_position = x[:, -1].reshape((3, 1))
            # Add to list
            pdata.append((x, R, a, v))

        return cls(pdata)
