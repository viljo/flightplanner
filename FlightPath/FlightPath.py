"""This module defines the `FlightPath` class, which represents a flight path as a sequence of `FlightEvent` objects.
It provides methods to render, plot, and manipulate the flight path.
Classes:
    FlightPath: Represents a flight path and provides methods to render and manipulate it."""
import numpy as np
import json
from FlightPath.TrackSymbolizer import TrackSymbolizer, TrackType
from FlightPath.TrackSymbolizer import TrackType
from qgis.core import QgsLineString, QgsPoint, QgsProject
from Units.Velocity import Velocity
from Units.Distance import Distance
from Units.Rotation import rotation_to_azimuth_degrees
from Units import Position
from FlightPath.FlightEvent import FlightEvent
from .curve_calculations import rotationMatrix, rotationMatrixAroundZaxis
from FlightPath.FlightRelation import FlightRelation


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
        self.initial_position = initial_position
        self.initial_velocity = initial_velocity

        if course is None:
            course = 0
        self.R = rotationMatrix(-course + np.radians(90), inclination)
        self.positive_flight_events: list[FlightEvent] = []
        self.negative_flight_events: list[FlightEvent] = []
        self.ptype = path_type

        self.is_wind_corrected = False
        self.wind_data = None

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

    def render(self) -> list[tuple[np.ndarray, np.ndarray]]:
        """
        Render the flight path by iterating through the flight events and
        updating the position and rotation for each event.

        Returns:
        list[tuple[np.ndarray, np.ndarray]]: A list of tuples where each
                tuple contains with the position (3xN ndarray) and rotation matrix
                (3x3 ndarray) for a flight event.
       """
        position_and_rotations = []

        previous_event_last_position = self.initial_position
        previous_event_rotation = self.R
        previous_event_velocity = self.initial_velocity
        data_exists = self.load_wind_data()

        # The negative flight events are rendered from (0,0,0) with no inital rotataion so that the rotation
        # can be applied after moving the endpoint of the curve to (0,0,0). The initial point is then added to
        # translate the curve


        # Use self.get_wind_correction() to get the wind correction vector here, somehow?
        for event in self.negative_flight_events:
            # Render all the events at (0,0) with no initial rotation
            event.set_initial_position(np.zeros((3, 1)))
            event.set_initial_rotation(np.eye(3))
            event.velocity = previous_event_velocity
            x, R = event.render_function()
            # Update R
            R = np.transpose(R)@previous_event_rotation
            for i in range(x.shape[1]):
                # Subtract last postition from the vector
                x[:, i] = x[:, i] - x[:, -1]
                # Apply rotation
                x[:, i] = R@x[:, i]
                # Add initial position
                x[:, i] = x[:, i] + previous_event_last_position.reshape((3,))

            # Update initial position and rotation of the event
            event.set_initial_position(x[:, 0].reshape((3, 1)))
            event.set_initial_rotation(R)
            previous_event_velocity = event.end_velocity()

            # Update R in every step
            course_change = event.get_course_change()
            event.set_R_by_delta_course(course_change)

            # Do a reverse wind correction
            x = self.get_wind_correction(event, x, data_exists)
            event.P = x

            # Add to list
            position_and_rotations.insert(0, (x, previous_event_rotation))

            # Update variables for next loop
            previous_event_last_position = x[:, 0].reshape((3, 1))
            previous_event_rotation = R

        # Update variables for
        previous_event_last_position = self.initial_position
        previous_event_rotation = self.R
        previous_event_velocity = self.initial_velocity
        # For the positive events, the rotation can be applied and kept track of during rendering
        for event in self.positive_flight_events:
            # Set initial conditions and render
            event.set_initial_position(previous_event_last_position)
            event.set_initial_rotation(previous_event_rotation)
            event.velocity = previous_event_velocity

            x, R = event.render_function()
            # Do wind correction
            x = self.get_wind_correction(event, x, data_exists)
            event.P = x
            # Update variables
            previous_event_rotation = R
            previous_event_last_position = x[:, -1].reshape((3, 1))
            # Add to list
            position_and_rotations.append((x, R))
            previous_event_velocity = event.end_velocity()

        return position_and_rotations

    def as_linestring(self) -> QgsLineString:
        """Render the flight path as a QgsLineString."""
        linestring = QgsLineString()
        for x, _ in self.render():
            for p in x.T:
                linestring.addVertex(QgsPoint(p[0], p[1], p[2]))
        return linestring

    def load_wind_data(self):
        """
        Loads wind data saved fromm WindCorrDialog.
        Returns:
            success (bool): Indicates if data was successfully loaded or not.
        """
        project = QgsProject.instance()
        data_json_str, success = project.readEntry("WindCorrection", "wind_data", "")
        if success and data_json_str:
            data = json.loads(data_json_str)
            self.wind_data = np.array([list(sub_dict.values()) for sub_dict in data.values()])
            self._set_wind_data_unit()
        
        try:
            if not self.wind_data:
                return False
        except ValueError:
            pass
        self.wind_data = self.wind_data.astype(float)
        return success
    
    def _set_wind_data_unit(self):
        """
        Load wind data units for conversion.
        """
        columns = len(self.wind_data[0,:])
        rows = len(self.wind_data[:,0])
        project = QgsProject.instance()
        units_json_str, units_data_exists = project.readEntry("WindCorrection", "wind_units")
        units = json.loads(units_json_str) if units_data_exists else {"alt_unit": str(Distance.Unit.M), "speed_unit": str(Velocity.Unit.MS)}

        for row in range(rows):
            for column in range(columns):
                self._do_unit_conversion(units, row, column)

    def _do_unit_conversion(self, units: dict, row: int, column: int):
        """
        Converts values to SI units for consistency in calculations. SI means that altitudes are in meters and speed are in m/s.
        """
        if column == 0:
            unit_type = "alt_unit"
        elif column == 2:
            unit_type = "speed_unit"
        else:
            return
        unit = Distance.Unit(units[unit_type]) if unit_type == "alt_unit" else Velocity.Unit.from_string(units[unit_type])
        instance = Distance(float(self.wind_data[row, column]), unit) if unit_type == "alt_unit" else Velocity(float(self.wind_data[row, column]), unit)
        self.wind_data[row, column] = instance.as_meters() if unit_type == "alt_unit" else instance.as_meters_per_second()

    def calculate_wind_vector(self, pos: np.array):
        """
        Reads wind data from table and constructed accurate vector for the height closest to input position.
        Args:
            pos (np.array): Position of the data point that is going to be wind corrected.
        """
        # Find the closest height to the input position.
        index = np.argmin(np.abs(self.wind_data[:, 0] - pos[2]))


        # Construct the wind velocity vector.
        wind_direction = float(self.wind_data[index, 1])
        wind_direction = (wind_direction + 180) % 360   #Turn wind direction 180 degrees
        wind_speed = float(self.wind_data[index, 2])
        self.wind_correction_vector = np.array([[wind_speed*np.sin(np.deg2rad(wind_direction))],
                                                [wind_speed*np.cos(np.deg2rad(wind_direction))],
                                                [0] ])

    def get_wind_correction(self, event: FlightEvent, position: np.array, data_exists: bool) -> np.ndarray:
        """
        Get the new wind corrected positions.
        Args:
            event (FlightEvent): Instance of the FlightEvent class.
            position (np.array): An array with the different positions for the event.
        Returns:
            position_and_rotations: describe this in a good way.
        """
        if not data_exists:
            return position

        #Initialize start parameters
        if event.isInPositiveTimeDomain():
            it_list = list(range(position.shape[1]))   #Iterate cronologically for positive events
            dt = event.dt
        else:
            it_list = list(reversed(range(position.shape[1]))) #Iterate backwards for negative events
            dt = -event.dt
        
        new_position = position.copy()
        
        #Do the correction
        for i in it_list:
            #Continue if first element
            if i == it_list[0]:
                continue

            # Calculate wind and direction vector
            self.calculate_wind_vector(position[:, i])
            R_vec = event.R[i,:,0]

            # Calculate wind pos diff
            wind_pos_diff = self.wind_correction_vector * dt

            # Project on course
            wind_pos_diff = (np.dot(wind_pos_diff.T, R_vec)) * R_vec

            index_direction = -1 if event.isInPositiveTimeDomain() else 1   # Previous index direction

            # Apply wind correction
            pos_diff = (position[:, i] - position[:, i + index_direction])
            new_position[:, i] = new_position[:, i + index_direction] + wind_pos_diff.T + pos_diff
                
        return new_position
        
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
                    ev = events[i]
                    ev.set_time(
                        ev.start_time + duration,
                        ev.end_time + duration
                    )
                    ev.velocity = events[i-1].end_velocity()

        if event not in self.events():
            return False

        update_times(self.positive_flight_events, event, -event.duration())
        update_times(self.negative_flight_events, event, event.duration())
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
                    ev = self.positive_flight_events[i]
                    ev.set_time(ev.start_time + new_event.duration(),
                                ev.end_time + new_event.duration())
                    ev.velocity = self.positive_flight_events[i -
                                                              1].end_velocity()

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
                    ev = self.negative_flight_events[i]
                    ev.set_time(
                        ev.start_time - new_event.duration(),
                        ev.end_time - new_event.duration()
                    )
                    ev.velocity = self.negative_flight_events[i -
                                                              1].end_velocity()

        new_event.get_theta()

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

        return fp

    def get_flight_path_from_relation(self, relation: FlightRelation | None):
        """ Generates a new FlightPath from a FlightRelation.

            Computes the new position, direction and velocity of the new FlightPath.
        Returns:
            FlightPath: A new FlightPath genrated by self and the FightRelation or self if input is None
        Raises:
            TypeError: If the relation object is not a `FlightRelation`, or `None`.
        """
        if relation is None:
            return self
        if isinstance(relation, FlightRelation):

            initial_position = self.initial_position + \
                self.R @ relation.translation_vector()
            initial_velocity = self.initial_velocity + relation.velocity()

            path = FlightPath(
                initial_position,
                initial_velocity
            )
            path.R = self.R @ relation.rotation()
            return path
        else:
            raise TypeError(
                "Relation is not FligtRelation or None")
