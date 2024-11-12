
from qgis.core import QgsCurve, QgsLineString, QgsFeature, QgsVectorLayer, QgsPoint, QgsPointXY, QgsProject, QgsTextAnnotation, QgsRendererCategory, QgsCategorizedSymbolRenderer, QgsSymbol
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtGui import QTextDocument
# from qgis.PyQt.QtWidgets import QMenuBar, QMainWindow, QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFormLayout, QLineEdit, QCheckBox, QDockWidget, QTableWidget, QListWidget, QHeaderView, QAbstractScrollArea, QButtonGroup
# from qgis.PyQt.QtCore import Qt, QRect, pyqtSignal
from qgis.PyQt.QtCore import QPointF, QSizeF                  
from .curve_calculations import rotationMatixAroundZaxis
from .FlightEvent import FlightEvent
import matplotlib.pyplot as plt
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
        assert start_time <= end_time, "Start time must be smaller than end time."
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
        return [event for event in self.flight_events if event.isActive]
    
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

        for event in self.get_path():
            if event.isActive:
                event.set_initial_position(previous_event_last_position)
                event.R = previous_event_rotation
                x, R = event.render_function()
                previous_event_rotation = R
                previous_event_last_position = x[:,-1].reshape((3,1))
                #Make list
                position_and_rotations.append((x,R))

        return position_and_rotations

        
    def plot(self):
        """Runs render and plots the result with pyplot"""
        position_and_rotations = self.render()
        ax = plt.figure().add_subplot(projection='3d')
        ax.scatter(0,0,0)
        i = 0 
        for (x, R) in position_and_rotations:
            ax.plot(x[0,:], x[1,:], x[2,:],label='%s data' % i)
            ax.legend(['turn %s' %i, ])
            i = i + 1

        plt.legend()

        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')

        plt.show()


    
    def add_event(self, new_event: FlightEvent):
        """
        Adds FlightEvent to FlightPath

        Is not responsible for updating rotation matices of FlightEvents (that is done by render())
        Note: A flight event can only be added inside another FlightEvent and within
                the FlightPath itself
        """
        #Assert that new FlightEvent is within FlighPath time bounds
        assert new_event.start_time >= self.start_time
        assert new_event.end_time <= self.end_time

        # First FlightEvent to be added to FlightPath
        if len(self.flight_events) == 0:
            self.flight_events.append(new_event)
            return

        new_flight_events = []
        for event in self.flight_events:
            if event.isActive:
                # Not reached event to place new event into
                if new_event.start_time > event.end_time:
                    new_flight_events.append(event)
                    continue
                # New event is inside of current event
                elif new_event.start_time >= event.start_time and new_event.end_time <= event.end_time:
                    # New event is inside of events time domain
                    if new_event.start_time > event.start_time and new_event.end_time < event.end_time:
                        new_flight_events.append(FlightEvent(event.start_time, new_event.start_time, event.dt, event.velocity, event.direction))
                        new_flight_events.append(new_event)
                        new_flight_events.append(FlightEvent(new_event.end_time, event.end_time, event.dt,  event.velocity, event.direction))
                    # New event replaces exiting event
                    elif new_event.start_time == event.start_time and new_event.end_time == event.end_time:
                        new_flight_events.append(new_event)
                    # New event modifies begining of event
                    elif new_event.start_time == event.start_time:
                        new_flight_events.append(new_event)
                        new_flight_events.append(FlightEvent(new_event.end_time, event.end_time, event.dt, event.velocity, event.direction))
                    # New event modifies end of event
                    elif new_event.end_time == event.end_time:
                        new_flight_events.append(FlightEvent(event.start_time, new_event.start_time, event.dt, event.velocity, event.direction))
                        new_flight_events.append(new_event)
                
                # Passed event to place new event into
                elif new_event.start_time < event.end_time:
                    new_flight_events.append(event)
                    continue
        self.flight_events = new_flight_events
    


    def changeDuration(self, new_end_time):
        """ Changes the duration of the flight path by changing the duration of the last event"""
        self.end_time = new_end_time
        # FE = self.flight_events.index[-1]
        #INTE KLAER