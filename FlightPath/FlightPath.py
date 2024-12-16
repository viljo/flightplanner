
from qgis.core import QgsLineString, QgsPoint
from .curve_calculations import rotationMatixAroundZaxis
from .FlightEvent import FlightEvent
import numpy as np


class FlightPath():
    """
    The `FlightPath` class represents a flight path, which is a sequence of flight events. It provides methods to render and plot the flight path.
    """

    def __init__(self, initial_position: np.ndarray, start_time: int, end_time: int, heading: float | None = None, inclination: float | None = None, flight_events: list[FlightEvent] = []):
        """
        Initializes a `FlightPath` object with the given parameters.
        
        Args:
            initial_position (np.ndarray): The initial position of the flight path as a 3D vector.
            start_time (int): The start time of the flight path.
            end_time (int): The end time of the flight path.
            heading (float, optional): The heading of the flight path. If not provided, the rotation matrix will be set to the identity matrix.
            inclination (float, optional): The inclination of the flight path. If not provided, the rotation matrix will be set to the identity matrix.
            flight_events (list[FlightEvent], optional): A list of `FlightEvent` objects that make up the flight path.
        
        Raises:
            AssertionError: If the start time is greater than the end time, or if the initial position is not a 3D vector.
        """
                
        # assert 0 <= angle <= 1, "Angles must be between 0 and 1."
        assert start_time <= end_time, "Start time must be less than end time."
        assert initial_position.shape == (3,1), "Initial position must be a 3D vector."
        self.start_time = start_time
        self.end_time = end_time
        self.initial_position = initial_position
        if heading is not None:
            self.R = rotationMatixAroundZaxis(heading + np.radians(90), inclination)
        else:
            self.R = np.eye(3)
        self.flight_events = flight_events

    def get_path(self) -> list[FlightEvent]:
        """
        Returns the path of the flight path as a list of tuples, where each tuple contains the position (3xN ndarray) and rotation matrix (3x3 ndarray) for a flight event.
        """
        return self.flight_events
    
    def duration(self) -> int:
        """
        Returns the duration of the flight path in seconds.
        """
        return self.end_time - self.start_time
    
    def render(self) -> list[tuple[np.ndarray, np.ndarray]]:
        """
       Renders the flight path by iterating through the flight events and updating the position and rotation for each event.
       
       Returns:
           list[tuple[np.ndarray, np.ndarray]]: A list of tuples where each tuple contains with the position (3xN ndarray) and rotation matrix (3x3 ndarray) for a flight event.
       """

        position_and_rotations = []
        #Set initial position and rotation
        previous_event_last_position = self.initial_position
        previous_event_rotation = self.R

        for event in self.flight_events:
            event.set_initial_position(previous_event_last_position)
            event.R = previous_event_rotation
            x, R = event.render_function()
            previous_event_rotation = R
            previous_event_last_position = x[:,-1].reshape((3,1))
            #Make list
            position_and_rotations.append((x,R))

        return position_and_rotations
    
    def as_linestring(self) -> QgsLineString:
        """
        Renders the flight path as a QgsLineString.
        """
        linestring= QgsLineString()
        for x, _ in self.render():
            for p in x.T:
                linestring.addVertex(QgsPoint(p[0], p[1], p[2]))
        return linestring

    def add_event(self, new_event: FlightEvent):
        """
        Adds FlightEvent to FlightPath

        Is not responsible for updating rotation matices of FlightEvents (that is done by render())
        Note: A flight event can only be added inside another FlightEvent and within
                the FlightPath itself
        """
        #Assert that new FlightEvent is within FlighPath time bounds
        assert new_event.start_time >= self.start_time, "New FlightEvent start time must be greater than or equal to FlightPath start time"
        assert new_event.end_time <= self.end_time, "New FlightEvent end time must be less than or equal to FlightPath end time"

        # First FlightEvent to be added to FlightPath
        if len(self.flight_events) == 0:
            self.flight_events.append(new_event)
            return

        new_flight_events = []
        for event in self.flight_events:
            if not event.isActive:
                continue
                # Not reached event to place new event into
            if new_event.preceedes(event):
                new_flight_events.append(event)
                continue
            # New event is inside of current event
            elif new_event.subsets(event):
                # New event is inside of events time domain
                if new_event.strictly_subsets(event):
                    new_flight_events.append(FlightEvent(event.start_time, new_event.start_time, event.velocity, event.direction, event.addon))
                    new_flight_events.append(new_event)
                    new_flight_events.append(FlightEvent(new_event.end_time, event.end_time, event.velocity, event.direction, event.addon))
                # New event replaces exiting event
                elif new_event.overlaps(event):
                    new_flight_events.append(new_event)
                # New event modifies begining of event
                elif new_event.initiates(event):
                    new_flight_events.append(new_event)
                    new_flight_events.append(FlightEvent(new_event.end_time, event.end_time, event.velocity, event.direction, event.addon))
                # New event modifies end of event
                elif new_event.concludes(event):
                    new_flight_events.append(FlightEvent(event.start_time, new_event.start_time, event.velocity, event.direction, event.addon))
                    new_flight_events.append(new_event)
            
            # Passed event to place new event into
            elif new_event.succeeds(event):
                new_flight_events.append(event)
        self.flight_events = new_flight_events

    def __iter__(self):
        """
        Returns an iterator object that can be used to iterate over the flight events in the flight path.
        """
        return iter(self.flight_events)