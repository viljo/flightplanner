import numpy as np
from .curve_calculations import rotationMatixAroundZaxis
from enum import IntEnum


class FlightEvent:
    """
    Represents a flight event with a specific start and end time, time step, rotation matrix, and generator function to calculate the flight path.

    Methods:
        set_initial_position(x: numpy.ndarray): Sets the initial position of the flight event.
        render_function(): Returns the result of calling the generator function with the current FlightEvent object.
    """
    DEFAULT_DT = 0.1

    class Direction(IntEnum):
        """
        An enumeration representing the possible directions for a flight event.

        LEFT: The flight event is moving to the left.
        RIGHT: The flight event is moving to the right.
        NONE: The flight event is not moving in any direction.
        """

        LEFT    = 0
        NONE    = 1
        RIGHT   = 2
        UP      = 3
        DOWN    = 4

    def __straight_flight(self):
        assert self.direction == FlightEvent.Direction.NONE, "Straight flight only works for NONE direction"
        x = np.zeros((3, self. N))
        x[:, 0] = self.initial_position.reshape((3, ))
        for i in range(0, self.N-1):
            x[:, i+1] = x[:, i] + (self.R@(np.multiply(self.velocity, self.dt))).reshape((3,))
        R = self.R  # Rotation stays the same for straight flight
        return x, R


    def __bank_right_flight(self):
        assert self.direction == FlightEvent.Direction.RIGHT, "Bank right flight only works for RIGHT direction"
        g = 9.81                                     # Gravity constant
        r = self.velocity[0, 0]**2/(g*np.tan(abs(self.theta)))  # Turning radius caused by turn
        omega = g*np.tan(abs(self.theta))/self.velocity[0, 0]   # Angular velocity
        delta_phi = omega*(self.end_time-self.start_time)       # Rotation caused by turn
        x = np.zeros((3, self. N))
        x[:, 0] = self.initial_position.reshape((3,))
        for i in range(0, self.N-1):
            deltat = self.dt*(i+1)
            increment = np.array([[r*np.sin(omega * deltat)], [-r*(1-np.cos(omega * deltat))], [0]])
            increment = self.R@increment
            x[:, i+1] = x[:, 0] + increment.reshape((3, ))
            delta_phi = -delta_phi

        #  Update rotation matix
        R = self.R@rotationMatixAroundZaxis(delta_phi)
        return x, R

    def __banking_left_flight(self):
        assert self.direction == FlightEvent.Direction.LEFT, "Banking left flight only works for LEFT direction"
        g = 9.81                                     # Gravity constant
        r = self.velocity[0, 0]**2/(g*np.tan(abs(self.theta)))  # Turning radius caused by turn
        omega = g*np.tan(abs(self.theta))/self.velocity[0, 0]   # Angular velocity
        delta_phi = omega*(self.end_time-self.start_time)       # Rotation caused by turn
        x = np.zeros((3, self. N))
        x[:, 0] = self.initial_position.reshape((3,))
        for i in range(0, self.N-1):
            deltat = self.dt*(i+1)
            increment = np.array([[r*np.sin(omega * deltat)],[r*(1-np.cos(omega * deltat))], [0]]).reshape((3,))
            increment = self.R@increment
            x[:, i+1] = x[:, 0] + increment
            delta_phi = delta_phi

        #  Update rotation matix
        R = self.R@rotationMatixAroundZaxis(delta_phi)
        return x, R

    def __ascend_flight(self):
        assert self.direction == FlightEvent.Direction.UP, "Ascend flight must be upward"
        g = 9.81                                     # Gravity constant
        r = self.velocity[0, 0]**2/(g*np.tan(abs(self.theta)))  # Turning radius caused by turn
        omega = g*np.tan(abs(self.theta))/self.velocity[0, 0]   # Angular velocity
        delta_phi = omega*(self.end_time-self.start_time)       # Rotation caused by turn
        x = np.zeros((3, self. N))
        x[:, 0] = self.initial_position.reshape((3,))
        for i in range(0, self.N-1):
            deltat = self.dt*(i+1)
            increment = np.array([[r*np.sin(omega * deltat)], [-r*(1-np.cos(omega * deltat))], [0]])
            increment = self.R@increment
            x[:, i+1] = x[:, 0] + increment.reshape((3, ))
            delta_phi = -delta_phi
        #  Update rotation matix
        R = self.R@rotationMatixAroundZaxis(delta_phi)
        return x, R

    def __descend_flight(self):
        assert self.direction == FlightEvent.Direction.DOWN, "Decending flight must be downward"
        g = 9.81                                     # Gravity constant
        r = self.velocity[0, 0]**2/(g*np.tan(abs(self.theta)))  # Turning radius caused by turn
        omega = g*np.tan(abs(self.theta))/self.velocity[0, 0]   # Angular velocity
        delta_phi = omega*(self.end_time-self.start_time)       # Rotation caused by turn
        x = np.zeros((3, self. N))
        x[:, 0] = self.initial_position.reshape((3,))
        for i in range(0, self.N-1):
            deltat = self.dt*(i+1)
            increment = np.array([[r*np.sin(omega * deltat)], [-r*(1-np.cos(omega * deltat))], [0]])
            increment = self.R@increment
            x[:, i+1 ] = x[:, 0] + increment.reshape((3, ))
            #  Update rotation matix
        R = self.R@rotationMatixAroundZaxis(delta_phi)
        return x, R

    __generators = {
        Direction.NONE: __straight_flight,
        Direction.RIGHT: __bank_right_flight,
        Direction.LEFT: __banking_left_flight,
        Direction.UP: __ascend_flight,
        Direction.DOWN: __descend_flight
    }

    def __init__(self, start_time:int, end_time: int, velocity: float | np.ndarray, direction: Direction, dt: float = DEFAULT_DT, theta: float = 0.0, R: np.ndarray | None = None,  isActive: bool = True):
        """
        Initializes a FlightEvent object with the given parameters.
        
        Args:
            start_time (int): The start time of the flight event.
            end_time (int): The end time of the flight event.
            velocity (float | np.ndarray): The velocity of the flight event. Can be a scalar or a 3x1 vector.
            direction (FlightEvent.Direction): The direction of the flight event.
            dt (float, optional): The time step for the flight event. Defaults to FlightEvent.DEFAULT_DT.
            theta (float, optional): The banking angle for the flight event. Must be between 0 and 1. Defaults to 0.0.
            R (np.ndarray | None, optional): The rotation matrix for the flight event. Defaults to None.
            isActive (bool, optional): Whether the flight event is active. Defaults to True.
        
        Raises:
            AssertError: If the banking angle is not between 0 and 1, or if the start and end times are the same.
            AssertError: If the velocity is not a scalar or a 3x1 vector.
            AssertError: If the velocity is not positive
        """
                
        # assert generator is not None, "Generator must not be None."
        assert 0 <= theta <= 60, "Banking angle must be between 0 and 60 degrees."
        assert start_time != end_time, "Start and end time must not be the same."
        assert start_time < end_time, "Start time must be less than end time."
        # assert R.shape == (3, 3), "Rotation matrix must be 3x3."

        # Time and step settings
        self.start_time = start_time
        self.end_time = end_time
        self.dt = dt
        if start_time < end_time:
            self.N = int((end_time-start_time)/self.dt)
        else:
            self.N = int((start_time-end_time)/self.dt)
        self.velocity = np.zeros((3, 1))
        if isinstance(velocity, np.ndarray):
            assert velocity.shape == (3, 1), "Velocity must be 3x1 vector."
            self.velocity = velocity
        else:
            self.velocity = np.zeros((3, 1))
            assert velocity > 0, "Velocity must be positive."
            self.velocity[0, 0] = velocity
        self.theta = np.radians(theta)    # Banking angle
        self.R = R                        # Rotation matrix
        self.initial_position = np.zeros((3, 1))
        self.isActive = isActive          # State of FE
        self.direction = direction

        # Generator can set a action for the flight path
        self.generator = self.__generators[self.direction]

    def set_initial_position(self, x):
        assert x.shape == (3, 1)
        self.initial_position = x

    def render_function(self):
        return self.generator(self)
    
    def subsets(self, event: 'FlightEvent'):
        """
        Returns True if the current FlightEvent constitutes a subset of the provided FlightEvent.
        
        Args:
            event (FlightEvent): The FlightEvent to compare.

        Returns:
            bool: True if the current FlightEvent constitutes a subset of the provided FlightEvent time range, False otherwise.
        """
                
        return self.start_time >= event.start_time and self.end_time <= event.end_time
    
    def strictly_subsets(self, event: 'FlightEvent'):
        """
        Returns True if the current FlightEvent intersects with the provided FlightEvent.

        Args:
            event (FlightEvent): The FlightEvent to compare.
        """
        return self.start_time > event.start_time and self.end_time < event.end_time
    
    def initiates(self, event: 'FlightEvent'):
        """
        Returns True if the current FlightEvent starts at the same time as the provided FlightEvent.
        
        Args:
            event (FlightEvent): The FlightEvent to compare.

        Returns:
            bool: True if the current FlightEvent starts at the same time as the provided FlightEvent, False otherwise.
        """
                
        return self.start_time == event.start_time

    def concludes(self, event: 'FlightEvent') -> bool:
        """
        Returns True if the current FlightEvent ends at the same time as the provided FlightEvent.
        Args:
            event (FlightEvent): The FlightEvent to compare.

        Returns:
            bool: True if the current FlightEvent ends at the same time as the provided FlightEvent, False otherwise.
        """
        return self.end_time == event.end_time

    def overlaps(self, event: 'FlightEvent') -> bool:
        """
        Returns True if the current FlightEvent overlaps with the provided FlightEvent in time.

        Args:
            event (FlightEvent): The FlightEvent to compare.
        """
        return self.initiates(event) and self.concludes(event)
    
    def preceedes(self, event: 'FlightEvent') -> bool:
        """
        Returns True if the current FlightEvent starts before the provided FlightEvent.
        Args:
            event (FlightEvent): The FlightEvent to compare.
            Returns:
            bool: True if the current FlightEvent starts before the provided FlightEvent, False otherwise.
        """
        return self.start_time < event.start_time
    
    def succeeds(self, event: 'FlightEvent') -> bool:
        """
        Returns True if the current FlightEvent starts after the provided FlightEvent.
        Args:
            event (FlightEvent): The FlightEvent to compare.
            Returns:
            bool: True if the current FlightEvent starts after the provided FlightEvent, False otherwise.
        """
        return self.start_time > event.end_time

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
