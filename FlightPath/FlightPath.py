"""This module defines the `FlightPath` class, which represents a flight path as a sequence of `FlightEvent` objects.
It provides methods to render, plot, and manipulate the flight path.
Classes:
    FlightPath: Represents a flight path and provides methods to render and manipulate it."""
import numpy as np
from FlightPath.TrackSymbolizer import TrackType
from Units.Position import Position
from qgis.core import QgsLineString, QgsPoint
from Units.Velocity import Velocity
from FlightPath.FlightEvent import FlightEvent
from .curve_calculations import rotationMatrix
from FlightPath.FlightRelation import FlightRelation
from FlightPath.PositionArray import PositionArray


class FlightPath():
    """
    The `FlightPath` class represents a flight path, which is a sequence of FlightEvent.

    It provides methods to render and plot the flight path.
    """

    def __init__(self,
                 initial_position: np.ndarray,
                 initial_velocity: Velocity,
                 course: float | None = None,
                 inclination: float | None = None,
                 path_type: TrackType = TrackType.TARGET
                 ):
        """
        Initializes a `FlightPath` object with the given parameters.

        Args:
            initial_position (np.ndarray): The initial position of the flight
            path as a 3D vector.
            start_time (int): The start time of the flight path.
            end_time (int): The end time of the flight path.
            initial_heading (float, optional): The initial_heading of the FlightPath from north.
                If not provided, the rotation matrix will be set to the identity
                matrix.
            inclination (float, optional): The inclination of the flight path.
                If not provided, the rotation matrix will be set to the identity
                matrix.
            flight_events (list[FlightEvent], optional): A list of FlightEvent
                that make up the flight path.

        Raises:
            AssertionError: If the start time is greater than the end time,
                or if the initial position is not a 3D vector.
        """

        assert initial_position.shape == (
            3, 1), "Initial position must be a 3D vector."

        if course is None:
            course = 0
        self.R = rotationMatrix(-course + np.radians(90), inclination)
        initial_velocity.altitude = initial_position[2, 0]
        self.initial_position = initial_position
        self.initial_velocity = initial_velocity
        self.positive_flight_events: list[FlightEvent] = []
        self.negative_flight_events: list[FlightEvent] = []
        self.ptype = path_type
        self.position_data: PositionArray = None
        self.should_render = True

    def events(self) -> list[FlightEvent]:
        """
        Return the path in the form of a list of FlightEvents in chronological order.
        """
        return list(reversed(self.negative_flight_events)) + self.positive_flight_events

    def duration(self) -> int:
        """Return the duration of the flight path in seconds."""
        return sum([e.duration() for e in self.events()])

    def length(self) -> float:
        """
        Return the length.

        Returns:
            The length of the flight path.
        """
        return self.as_linestring().length3D()

    def render(self) -> PositionArray:
        """
        Render the flight path by iterating through the flight events and
        updating the position and rotation for each event.

        Returns:
            PositionArray: A list of tuples where each
                tuple contains with the position (3xN ndarray) and rotation matrix
                (3x3 ndarray) for a flight event.
       """
        if not self.should_render:
            return self.position_data

        self.position_data = PositionArray(sum([e.N for e in self.events()]))
        last_event_offset = sum([e.N for e in self.negative_flight_events])
        initial_offset = last_event_offset

        previous_event_last_position = self.initial_position
        previous_event_rotation = self.R
        previous_event_velocity = self.initial_velocity

        # The negative flight events are rendered from (0,0,0) with no inital rotataion so that the rotation
        # can be applied after moving the endpoint of the curve to (0,0,0). The initial point is then added to
        # translate the curve

        # Use self.get_wind_correction() to get the wind correction vector here, somehow?
        for event in self.negative_flight_events:
            # Render all the events at (0,0) with no initial rotation
            event.set_initial_position(np.zeros((3, 1)))
            event.R = np.eye(3)
            event.velocity = previous_event_velocity
            position_data: PositionArray = event.render_function()
            # Update R
            last_position_view = position_data[-1]
            R = np.transpose(last_position_view.r)@previous_event_rotation

            # Update position
            for i in range(event.N):
                current = position_data[i]
                # Subtract last postition from the vector
                current.p -= last_position_view.p
                # Apply rotation
                current.p = R@current.p
                # Add initial position
                current.p += previous_event_last_position
                current.r = np.transpose(current.r)@previous_event_rotation

            # Update initial position and rotation of the event
            first_pdata = position_data[0]
            event.set_initial_position(first_pdata.p)
            event.R = R
            previous_event_velocity = event.end_velocity()
            # Add to list
            self.position_data[last_event_offset-event.N] = position_data
            # Update variables for next loop
            previous_event_last_position = event.initial_position
            previous_event_rotation = event.R
            last_event_offset -= event.N

        # Update variables for
        previous_event_last_position = self.initial_position
        previous_event_rotation = self.R
        previous_event_velocity = self.initial_velocity
        last_event_offset = initial_offset
        # For the positive events, the rotation can be applied and kept track of during rendering
        for event in self.positive_flight_events:
            # Set initial conditions and render
            event.set_initial_position(previous_event_last_position)
            event.R = previous_event_rotation
            event.velocity = previous_event_velocity
            position_data = event.render_function()
            last_pdata = position_data[-1]
            # Update variables
            previous_event_rotation = last_pdata.r
            previous_event_last_position = last_pdata.p
            # Add to list
            self.position_data[last_event_offset] = position_data
            previous_event_velocity = event.end_velocity()
            last_event_offset += event.N

        return self.position_data

    def as_linestring(self) -> QgsLineString:
        """Render the flight path as a QgsLineString."""
        linestring = QgsLineString()
        v: PositionArray = self.render()
        for point in v.p:
            linestring.addVertex(
                QgsPoint(point[0, 0], point[1, 0], point[2, 0]))
        return linestring

    def contains_event(self, event: FlightEvent) -> bool:
        """
        Check if the FlightPath contains the given FlightEvent.
        """
        return event in self.negative_flight_events or event in self.positive_flight_events

    def modify_event(self, current_event: FlightEvent, new_event: FlightEvent):
        """
        Modifies an existing FlightEvent and its split parts

        Args:
            current_event: The original event to modify
            new_event: The new event properties to apply

        Note: Uses `add_event`'s splitting logic to handle overlapping events
        """

        if current_event != new_event:
            if self.remove_event(current_event):
                self.add_event(new_event)

    def remove_event(self, event: FlightEvent) -> bool:
        """
        Removes a FlightEvent from the FlightPath.

        Args:
            event (FlightEvent): The FlightEvent to remove.
        Raises:
            ValueError: If the event is not in the path.
        Note:
            Will update the start and end times of the events after the removed event.
        """
        def update_times(events: list[FlightEvent], event: FlightEvent, duration: int):
            if not event in events:
                return
            index = events.index(event)
            events.remove(event)
            if index < len(events):
                for i in range(index, len(events)):
                    events[i].start_time += duration
                    events[i].end_time += duration

        if event not in self.events():
            return False

        update_times(self.positive_flight_events, event, -event.duration())
        update_times(self.negative_flight_events, event, event.duration())
        self.should_render = True
        return True

    def add_event(self, new_event: FlightEvent):
        """
        Add FlightEvent to FlightPath.


        Args:
            new_event (FlightEvent): The FlightEvent to add.
        Note:
            A flight event can only be added inside another FlightEvent and within
            the FlightPath itself.

            Is not responsible for updating rotation matices of FlightEvents
            (that is done by render())
        """

        assert not new_event.overlaps_t0(), "New event start_time must not overlap t=0"
        new_event.velocity = self.initial_velocity

        if new_event.isInPositiveTimeDomain():
            # First event to be added to list
            if not self.positive_flight_events:
                assert new_event.start_time == 0, "First event must adhere to t=0"
                self.positive_flight_events.append(new_event)
            elif new_event in self.positive_flight_events:
                # New event if already in list
                return
            # New event if after last event, place last if eligble
            elif new_event.succeeds(self.positive_flight_events[-1]):
                assert not new_event.strictly_succeeds(self.positive_flight_events[-1]), (
                    f"New event (start_time={new_event.start_time},"
                    f"end_time={new_event.end_time}) is not eligiable to add to path,"
                    f"where last event has end time={self.positive_flight_events[-1].end_time}")
                new_event.velocity = self.positive_flight_events[-1].end_velocity(
                )
                self.positive_flight_events.append(new_event)
            # Insertion between events in list
            else:
                for i, event in enumerate(self.positive_flight_events):
                    if new_event.initiates(event):
                        # Insert new event on event's place
                        new_event.velocity = event.end_velocity()
                        self.positive_flight_events.insert(i, new_event)
                        break
                # If event has been added, add duration to all remaining events
                assert new_event in self.positive_flight_events, (
                    f"New event (start_time={new_event.start_time},"
                    f"end_time={new_event.end_time}) is not eligiable to add to path")
                for i in range(self.positive_flight_events.index(new_event)+1, len(self.positive_flight_events)):
                    self.positive_flight_events[i].start_time += new_event.duration()
                    self.positive_flight_events[i].end_time += new_event.duration()
                    self.positive_flight_events[i].velocity = self.positive_flight_events[i-1].end_velocity()

        elif not new_event.isT0():  # Negative events
            # First event to be added to list
            if not self.negative_flight_events:
                assert new_event.end_time == 0, "First event must adhere to t=0"
                self.negative_flight_events.append(new_event)
            elif new_event in self.negative_flight_events:
                # New event if already in list
                return
            # New event if after last event, place last
            elif new_event.preceedes(self.negative_flight_events[-1]):
                assert not new_event.strictly_preceedes(self.negative_flight_events[-1]), (
                    f"New event (start_time={new_event.start_time},"
                    f"end_time={new_event.end_time}) is not eligiable to add to path,"
                    f"where last event has end time={self.negative_flight_events[-1].end_time}")
                new_event.velocity = self.negative_flight_events[-1].end_velocity(
                )
                self.negative_flight_events.append(new_event)
            # Insertion between events in list
            else:
                for i, event in enumerate(self.negative_flight_events):
                    if new_event.concludes(event):
                        # Insert new event on events place
                        event.velocity = new_event.end_velocity()
                        self.negative_flight_events.insert(i, new_event)
                        break
                # If event has been added, add duration to all remaining events
                assert new_event in self.negative_flight_events, (
                    f"New event (start_time={new_event.start_time},"
                    f"end_time={new_event.end_time}) is not eligiable to add to path")
                for i in range(self.negative_flight_events.index(new_event)+1, len(self.negative_flight_events)):
                    # Remove duration to all remaining events
                    self.negative_flight_events[i].start_time -= new_event.duration()
                    self.negative_flight_events[i].end_time -= new_event.duration()
                    self.negative_flight_events[i].velocity = self.negative_flight_events[i-1].end_velocity()

        self.should_render = True

    def to_dict(self) -> dict:
        """
        Converts the FlightPath to a JSON dictionary.
        Returns:
            dict: A dictionary containing the JSON data for the FlightPath.
        """
        return {
            "initial_position": Position.from_ndarray(self.initial_position).to_dict(),
            "initial_velocity": self.initial_velocity.to_dict(),
            "R": self.R.tolist(),
            "positive_flight_events": [event.to_dict() for event in self.positive_flight_events],
            "negative_flight_events": [event.to_dict() for event in self.negative_flight_events]
        }

    def get_event_position_data(self, event: FlightEvent) -> PositionArray | None:
        """
        Get the position data for a given FlightEvent.
        Args:
            event (FlightEvent): The FlightEvent to get the position data for.
        Returns:
            Optional[PositionArray]: The position data for the given FlightEvent.
        """
        if not self.position_data:
            return None
        if event in self.negative_flight_events:
            current_index = 0
            for e in reversed(self.negative_flight_events):
                if e == event:
                    return PositionArray(self.position_data[current_index:current_index+e.N])
                current_index += e.N
        elif event in self.positive_flight_events:
            # calculate where t0 is in position data
            current_index = sum([e.N for e in self.negative_flight_events])
            for e in self.positive_flight_events:
                if e == event:
                    return PositionArray(self.position_data[current_index:current_index+e.N])
                current_index += e.N
        return None

    def __iter__(self):
        """Return an iterator object that can be used to iterate over the flight events in the flight path."""
        return iter(self.events())

    def __len__(self):
        """Return the number of flight events in the flight path."""
        return len(self.events())

    def __bool__(self):
        """Return True if the FlightPath is not empty, False otherwise."""
        return bool(self.events())

    def __getitem__(self, index):
        """Return the flight event at the specified index."""
        return self.events()[index]

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, FlightPath):
            return False
        return (np.allclose(self.initial_position, value.initial_position)
                and self.initial_velocity == value.initial_velocity
                and np.allclose(self.R, value.R)
                and self.ptype == value.ptype)

    def __ne__(self, value: object) -> bool:
        return not self.__eq__(value)

    @classmethod
    def from_dict(cls, json_data: dict) -> 'FlightPath':
        """
        Loads a FlightPath from a JSON dictionary.
        Args:
            json_data (dict): A dictionary containing the JSON data to load.
        """
        assert all(key in json_data for key in ["initial_position", "initial_velocity", "R", "positive_flight_events", "negative_flight_events"]), (
            "Missing key in json_data")
        initial_position = Position.from_dict(
            json_data["initial_position"]).to_ndarray()
        initial_velocity = Velocity.from_dict(
            json_data["initial_velocity"])

        R = np.array(json_data["R"])

        fp = FlightPath(initial_position, initial_velocity)
        fp.R = R

        if "positive_flight_events" in json_data:
            events = sorted(
                [FlightEvent.from_dict(event)
                 for event in json_data["positive_flight_events"]],
                key=lambda event: event.start_time)
            for event in events:
                fp.add_event(event)

        if "negative_flight_events" in json_data:
            events = sorted(
                [FlightEvent.from_dict(event)
                 for event in json_data["negative_flight_events"]],
                key=lambda event: event.start_time,
                reverse=True)
            for event in events:
                fp.add_event(event)

        fp.should_render = True

        return fp

    def __sub__(self, other: object) -> 'FlightPath':
        """
        Subtracts another FlightPath from this one.
        Args:
            other (`FlightPath` | `FlightRelation` | `None`): The FlightPath to subtract.
        Returns:
            FlightPath: A new FlightPath representing the difference between the two FlightPaths.
        Raises:
            TypeError: If the other object is not a `FlightPath`, a `FlightRelation`, or `None`.
        Note:
            The subtraction operation using two `FlightPaths` is performed in-place, meaning that the original FlightPath is modified.
            Modifies position, velocity, and R of self.
            Using `FlightRelation` will return a new FlightPath, without any events.
            Subtracting a `FlightPath` with `None` return self.
        """
        if other is None:
            return self
        if isinstance(other, FlightRelation):
            initial_position = self.initial_position + self.R @ other.translation_vector()
            initial_velocity = self.initial_velocity + other.velocity()

            path = FlightPath(
                initial_position,
                initial_velocity,
                path_type=self.ptype,
            )
            path.R = self.R @ other.rotation()
            return path
        if not isinstance(other, FlightPath):
            raise TypeError(
                "Subtraction can only be performed between two FlightPaths or a FlightPath and a FlightRelation.")

        self.initial_position @= other.initial_position.to_ndarray()
        self.initial_velocity += other.initial_velocity
        self.R @= other.R
        return self
