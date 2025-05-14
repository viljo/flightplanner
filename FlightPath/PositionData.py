from dataclasses import dataclass
import numpy as np
from FlightPath.PositionParameters import PositionParameters
from Units.Position import Position
from Units.Velocity import Velocity
from FlightPath.FlightEvent import FlightEvent


@dataclass(frozen=True)
class PositionData():
    positions: list[PositionParameters]

    def get_event(self, event: FlightEvent, offset: int = 0) -> list[PositionParameters]:
        """
        Get the positions for the given event

        Args:
            event(FlightEvent): The event to get the positions for
        Return:
            list[PositionParameters]: The positions for the given event
        """
        assert self.positions, "Positions must be set"
        assert offset <= 0, "Offset must be less or equal to zero."
        assert event.start_time - \
            offset >= 0, "Event start time minus offset must be greater than or equal to 0"
        return self.positions[int((event.start_time - offset)/event.dt):int((event.end_time-offset)/event.dt)]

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
    def from_FlightEvents(cls, initial_parameters: PositionParameters,
                          negative_events: list[FlightEvent],
                          positive_events: list[FlightEvent],
                          accelerations: list[np.ndarray]
                          ) -> 'PositionData':
        """
        Create a PositionData object from a list of FlightEvents.

        Args:
            initial_parameters (PosittionParameters): T0 parameters
            negative_events (list[FlightEvent]): list of negative events
            positive_events (list[FlightEvent]): list of positive events
        """
        pdata: list[PositionParameters] = []

        previous_params = PositionParameters(
            initial_parameters.position,
            initial_parameters.rotation,
            initial_parameters.acceleration,
            initial_parameters.velocity
        )

        # The negative flight events are rendered from (0,0,0) with no inital rotataion so that the rotation
        # can be applied after moving the endpoint of the curve to (0,0,0). The initail point is then added to
        # translate the curve
        for event in negative_events:
            # Render all the events at (0,0) with no initial rotation
            event.set_initial_position(np.zeros((3, 1)))
            event.R = np.eye(3)
            event.velocity = previous_params.velocity
            x, Rs, a, v = event.render_function()
            # Update R
            R = np.transpose(Rs[-1])@previous_params.rotation
            for i in range(x.shape[1]):
                # Subtract last postition from the vector
                x[:, i] = x[:, i] - x[:, -1]
                # Apply rotation
                x[:, i] = (R@x[:, i].reshape(3, 1)).flatten()
                # Add initial position
                x[:, i] = x[:, i] + previous_params.position.reshape((3,))

            # Update initial position and rotation of the event
            event.set_initial_position(x[:, 0].reshape((3, 1)))
            event.R = R
            previous_params.velocity = event.end_velocity()
            # Add to list
            pdata[:0] = [PositionParameters(x, r, a, v)
                         for x, r, a, v in zip(x.T, Rs, a, v)]
            # Update variables for next loop
            previous_params.position = x[:, 0].reshape((3, 1))
            previous_params.rotation = R

        # Update variables for
        previous_params.position = initial_parameters.position
        previous_params.rotation = initial_parameters.rotation
        previous_params.velocity = initial_parameters.velocity
        # For the positive events, the rotation can be applied and kept track of during rendering
        for event in positive_events:
            # Set initial conditions and render
            event.set_initial_position(previous_params.position)
            event.R = previous_params.rotation
            event.velocity = previous_params.velocity
            x, Rs, a, v = event.render_function()
            # Update variables
            previous_params.rotation = Rs[-1]
            previous_params.position = x[:, -1].reshape((3, 1))
            previous_params.velocity = event.end_velocity()
            # Add to list
            pdata.extend([PositionParameters(
                x.reshape((3, 1)), r, a, v) for x, r, a, v in zip(x.T, Rs, a, v)])

        return cls(pdata)
