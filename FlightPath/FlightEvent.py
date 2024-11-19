import numpy as np
from qgis.core import QgsLineString, QgsGeometry
from qgis.core import Qgis
import matplotlib.pyplot as plt
from .curve_calculations import rotationMatixAroundZaxis
from enum import IntEnum


class FlightEvent:
    """
    Represents a flight event with a specific start and end time, time step, rotation matrix, and generator function to calculate the flight path.

    Methods:
        set_initial_position(x: numpy.ndarray): Sets the initial position of the flight event.
        render_function(): Returns the result of calling the generator function with the current FlightEvent object.
    """

    class Direction(IntEnum):
        """
        An enumeration representing the possible directions for a flight event.

        LEFT: The flight event is moving to the left.
        RIGHT: The flight event is moving to the right.
        NONE: The flight event is not moving in any direction.
        """

        LEFT = 0
        NONE = 1
        RIGHT = 2

    
    class AddOn:
        """
        Represents an add-on option for a flight event.
        
        Attributes:
            count (int): The number of times the add-on option is applied.
            value (float): The value of the add-on option.
            type (Option): The type of the add-on option.
        
        The `Option` class is an enumeration that represents the possible types of add-on options:
            NONE: No add-on option.
            CORRIDOR: A corridor add-on option.
            SUN_FEATHER: A sun feather add-on option.
            DELAY_TURN: A delay turn add-on option.
        """
                
        class Option(IntEnum):
            NONE        = 0
            CORRIDOR    = 1
            SUN_FEATHER = 2
            DELAY_TURN  = 3

        def __init__(self, option: Option, value: float = 0, count: int = 0):
            self.count = count
            self.value = value
            self.option = option

        def apply(self, geo: QgsGeometry) -> QgsGeometry:
            """
            Applies the add-on option to the given line.
            """
            if self.option == self.Option.NONE:
                return geo

            geometries = [geo]

            if self.option == self.Option.CORRIDOR:
                # value is the radius of the corridor
                for i in range(1, self.count + 1):
                    offset = i * self.value
                    # Create right parallel line
                    right_offset = geo.offsetCurve(offset, 1, Qgis.JoinStyle.Round, 1)
                    geometries.append(right_offset)
                    
                    # Create left parallel line
                    left_offset = geo.offsetCurve(-offset, 1, Qgis.JoinStyle.Round, 1)
                    geometries.append(left_offset)
            elif self.option == self.Option.SUN_FEATHER:
                # value is the radius of the sun feather
                for i in range(1, self.count + 1):
                    offset = i * self.value * (1 + i/self.count)
                    # Create right parallel line
                    right_offset = geo.offsetCurve(offset, 1, Qgis.JoinStyle.Round, 1)
                    geometries.append(right_offset)
                    # Create left parallel line
                    left_offset = geo.offsetCurve(-offset, 1, Qgis.JoinStyle.Round, 1)
                    geometries.append(left_offset)

                                      
            # Combine all geometries
            return QgsGeometry.collectGeometry(geometries)


    def __init__(self, start_time:int, end_time: int, dt: float, velocity: float | np.ndarray, direction: Direction,  addon: AddOn, theta: float = 0.0, R: np.ndarray | None = None,  isActive: bool = True):
        """
        Initialize a FlightEvent object with the given parameters.

        Parameters:
            start_time (int): The start time of the flight event.
            end_time (int): The end time of the flight event.
            dt (float): The time step for the flight event.
            R (numpy.ndarray): The initial rotation matrix for the flight event.
            theta (float, optional): The banking angle for the flight event, if applicable. Defaults to 0.0.

        Attributes:
            start_time (float): The start time of the flight event.
            end_time (float): The end time of the flight event.
            dt (float): The time step for the flight event.
            N (int): The number of time steps in the flight event.
            v (int): The velocity vector for the flight event.
            theta (float): The banking angle for the flight event, if applicable.
            R (numpy.ndarray): The rotation matrix for the flight event.
            initial_position (numpy.ndarray): The initial position for the flight event.
            isActive (bool): The state of the flight event.
        """
        # assert generator is not None, "Generator must not be None."
        assert 0 <= np.radians(theta) <= 1, "Banking angle must be between 0 and 1."
        assert start_time != end_time, "Start and end time must ont be the same."
        assert dt > 0, "Time step must be positive."
        # assert R.shape == (3, 3), "Rotation matrix must be 3x3."

        def __straight_flight_function(FE: 'FlightEvent'):
            x = np.zeros((3, FE. N))
            x[:, 0] = FE.initial_position.reshape((3, ))
            for i in range(0, FE.N-1):
                x[:, i+1] = x[:, i] + (FE.R@(np.multiply(FE.velocity, FE.dt))).reshape((3,))
            R = FE.R  # Rotation stays the same for straight flight
            return x, R


        def __banking_angle_flight(FE: 'FlightEvent'):
            assert FE.direction != FlightEvent.Direction.NONE, "Theta cannot be 0 for banking angle flight"
            g = 9.81                                     # Gravity constant
            r = FE.velocity[0, 0]**2/(g*np.tan(abs(FE.theta)))  # Turning radius caused by turn
            omega = g*np.tan(abs(FE.theta))/FE.velocity[0, 0]   # Angular velocity
            delta_phi = omega*(FE.end_time-FE.start_time)       # Rotation caused by turn
            x = np.zeros((3, FE. N))
            x[:, 0] = FE.initial_position.reshape((3,))
            for i in range(0, FE.N-1):
                deltat = FE.dt*(i+1)
                if FE.direction == FlightEvent.Direction.RIGHT:
                    increment = np.array([[r*np.sin(omega * deltat)], [-r*(1-np.cos(omega * deltat))], [0]])
                    increment = FE.R@increment
                    x[:, i+1] = x[:, 0] + increment.reshape((3, ))
                    delta_phi = -delta_phi

                else:
                    increment = np.array([[r*np.sin(omega * deltat)],[r*(1-np.cos(omega * deltat))], [0]]).reshape((3,))
                    increment = FE.R@increment
                    x[:, i+1] = x[:, 0] + increment
                    delta_phi = delta_phi

            #  Update rotation matix
            R = FE.R@rotationMatixAroundZaxis(delta_phi)
            return x, R
        
        if direction == FlightEvent.Direction.NONE:
            self.generator = __straight_flight_function
        else:
            self.generator = __banking_angle_flight

        # Time and step settings
        self.start_time = start_time
        self.end_time = end_time
        self.dt = dt
        self.N = int((self.duration()/self.dt))
        # Generator can set a action for the flight path
        #   ex: straight flight, curve by banking angle, velocity change
        self.velocity = np.zeros((3, 1))
        if isinstance(velocity, np.ndarray):
            assert velocity.shape == (3, 1), "Velocity must be 3x1 vector."
            self.velocity = velocity
        else:
            self.velocity = np.zeros((3, 1))
            assert velocity > 0, "Velocity must be positive."
            self.velocity[0, 0] = velocity
        self.theta = theta                # Banking angle
        self.R = R                        # Rotation matrix
        self.initial_position = np.zeros((3, 1))
        self.isActive = isActive          # State of FE
        self.direction = direction
        self.addon = addon

    def set_initial_position(self, x):
        assert x.shape == (3, 1)
        self.initial_position = x

    def duration(self):
        """
        Returns the duration of the flight event.
        Returns:
            The duration of the flight event.
        """
        if self.start_time < self.end_time:
            return self.end_time - self.start_time
        else:
            return self.start_time - self.end_time

    def render_function(self):
        """
        Renders the flight event using the specified generator function.
        
        Returns:
            The result of calling the generator function with the current FlightEvent instance.
        """
                
        return self.generator(self)


# PREDEFINED RENDER FUNCTIONS



# def main():
#     flight_path = FlightPath(initial_position= np.zeros((3,1)), angle = np.radians(30) , start_time = -10, end_time = 300)

#     flight_path.addFlightEvent(FlightEvent(start_time = -10, end_time = 300, dt = 0.01, R = np.eye(3), generator = straight_flight_function))
#     flight_path.addFlightEvent(FlightEvent(start_time = 100, end_time = 300, dt = 0.01, R = np.eye(3), generator = banking_angle_flight, theta= np.radians(30)))
#     flight_path.addFlightEvent(FlightEvent(start_time = 0, end_time = 10, dt = 0.01, R = np.eye(3), generator = banking_angle_flight, theta= np.radians(30)))
#     flight_path.addFlightEvent(FlightEvent(start_time = 20, end_time = 30, dt = 0.01, R = np.eye(3), generator = banking_angle_flight, theta = -np.radians(30)))
    
    

#     flight_path.plot()
    

# if __name__=="__main__":
#     main()
