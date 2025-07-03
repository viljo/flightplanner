"""
This module defines the FlightEvent class, which represents a flight event with a specific start and end time,
time step, rotation matrix, and generator function to calculate the flight path. It also includes nested classes
for Direction and AddOn options, which provide additional functionality for the flight event.
Classes:
    FlightEvent:
    Represents a flight event with various attributes and methods to calculate and render the flight path.
    FlightEvent.Direction:
    An enumeration representing the possible directions for a flight event.
    FlightEvent.AddOn:
    Represents an add-on option for a flight event, with nested Option enumeration for different types of add-ons.
Functions:
    duration(): Returns the duration of the flight event.
    length(): Returns the length of the flight event.
    isInPositiveTimeDomain(): Checks if the flight event is in the positive time domain.
    overlaps_t0(): Checks if the flight event overlaps with time zero.
    as_geometry() -> QgsGeometry: Returns a LineString object representing the flight path of the FlightEvent.
    subsets(event: 'FlightEvent'): Checks if the current FlightEvent constitutes a subset of the provided FlightEvent.
    strictly_subsets(event: 'FlightEvent'):
    Checks if the current FlightEvent strictly intersects with the provided FlightEvent.
    initiates(event: 'FlightEvent'):
    Checks if the current FlightEvent starts at the same time as the provided FlightEvent.
    concludes(event: 'FlightEvent') -> bool:
    Checks if the current FlightEvent ends at the same time as the provided FlightEvent.
    overlaps(event: 'FlightEvent') -> bool:
    Checks if the current FlightEvent overlaps with the provided FlightEvent in time.
    preceedes(event: 'FlightEvent') -> bool:
    Checks if the current FlightEvent starts before the provided FlightEvent.
    succeeds(event: 'FlightEvent') -> bool:
    Checks if the current FlightEvent starts after the provided FlightEvent.
    from_dict(data: dict): Creates a FlightEvent object from a dictionary.
    to_dict(): Converts the FlightEvent object to a dictionary.
"""
import numpy as np
import math
from enum import IntEnum
import numpy as np
from FlightPath.PositionData import PositionData
from Units.Distance import Distance
from qgis.core import QgsGeometry, QgsLineString, QgsPoint, QgsPointXY, QgsWkbTypes
from qgis.utils import Qgis
from Units.Velocity import Velocity
from Units.Acceleration import Acceleration
from .curve_calculations import rotationMatrix


class FlightEvent:
    """
    Represents a flight event with a specific start and end time, time step,
    rotation matrix, and generator function to calculate the flight path.

    Methods:
        set_initial_position(x: numpy.ndarray): Sets the initial position of the flight event.
        render_function(): Returns the result of calling the generator function with the current FlightEvent object.
    """
    DEFAULT_DT = 0.1

    class Type(IntEnum):
        """Declares the type of the flight event. Used by the gui"""
        BY_DURATION = 0
        BY_LENGTH = 1

    class Direction(IntEnum):
        """
        An enumeration representing the possible directions for a flight event.

        NONE: The flight event is not moving in an unchanged direction.
        LEFT: The flight event is moving to the left.
        RIGHT: The flight event is moving to the right.
        UP: The flight event is moving upwards.
        DOWN: The flight event is moving downwards.
        """

        NONE = 0
        LEFT = 1
        RIGHT = 2
        UP = 3
        DOWN = 4

        def __repr__(self) -> str:
            return str(self)

        def __str__(self) -> str:
            match self:
                case FlightEvent.Direction.LEFT:
                    return "Left"
                case FlightEvent.Direction.NONE:
                    return "No turn"
                case FlightEvent.Direction.RIGHT:
                    return "Right"
                case FlightEvent.Direction.UP:
                    return "Ascending"
                case FlightEvent.Direction.DOWN:
                    return "Descending"

    class TurnType(IntEnum):

        NONE = 0
        BANK = 1
        COURSE = 2

        def __repr__(self) -> str:
            return str(self)

        def __str__(self) -> str:
            match self:
                case FlightEvent.TurnType.BANK:
                    return "Bank"
                case FlightEvent.TurnType.COURSE:
                    return "Course"
                case FlightEvent.TurnType.NONE:
                    return "No turn"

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
            """Addon option represents the possible types of add-on options."""
            NONE = 0
            CORRIDOR = 1
            SUN_FEATHER = 2
            DELAY_TURN = 3

            def __repr__(self) -> str:
                return str(self)

            def __str__(self) -> str:
                match self:
                    case FlightEvent.AddOn.Option.NONE:
                        return "No addon"
                    case FlightEvent.AddOn.Option.CORRIDOR:
                        return "Corridor"
                    case FlightEvent.AddOn.Option.SUN_FEATHER:
                        return "Sun feather"
                    case FlightEvent.AddOn.Option.DELAY_TURN:
                        return "Delay turn"

        def __init__(self, option: Option, value: int = 0, count: int = 0):
            self.count = count
            self.value = value
            self.option = option

        def width(self) -> float:
            """
            Returns the width of the add-on option.
            """
            if self.count == 0:
                return 0
            return self.value

        def to_dict(self):
            return {
                "option": self.option.value,
                "value": self.value,
                "count": self.count
            }

        @staticmethod
        def from_dict(data: dict):
            assert all(key in data for key in ["option", "value", "count"])
            return FlightEvent.AddOn(
                FlightEvent.AddOn.Option(data["option"]),
                int(data["value"]),
                int(data["count"])
            )

    def __straight_flight(self):
        """Calculate an event with a straight flight path."""
        self.P[:, 0] = self.initial_position.reshape((3,))
        self.V[:, 0] = self.velocity.as_vector().reshape((3,))
        acceleration = self.delta_velocity.as_vector() / self.duration()
        self.A[:, 0] = acceleration.reshape((3,))

        for i in range(0, self.N-1):
            self.A[:, i+1] = self.A[:, i]
            self.V[:, i+1] = self.V[:, i] + self.A[:, i] * self.dt
            p_inc = self.R[0, :, :]@(self.V[:, i] *
                                     self.dt + (self.A[:, i]/2)*self.dt**2)
            self.P[:, i+1] = self.P[:, i] + p_inc

        # Set R to the same all over since we have no change of rotation
        self.set_R(self.R[0, :, :])
        R = self.get_final_rotation()  # Rotation stays the same for straight flight
        return self.P, R

    def __bank_right_flight(self):
        """Calculate an event with a bank right flight path."""
        # assert self.direction == FlightEvent.Direction.RIGHT, "Bank right flight only works for RIGHT direction"
        g = 9.81                                     # Gravity constant
        r = self.velocity.as_meters_per_second()**2/(g*np.tan(abs(self.theta))
                                                     )  # Turning radius caused by turn
        omega = g*np.tan(abs(self.theta)) / \
            self.velocity.as_meters_per_second()   # Angular velocity
        delta_phi = omega*self.duration()       # Rotation caused by turn
        self.P[:, 0] = self.initial_position.reshape((3, ))
        self.set_R_by_delta_course(-delta_phi)  # Update Rot with delta_phi
        for i in range(0, self.N-1):
            deltat = self.dt*(i+1)
            increment = np.array(
                [[r*np.sin(omega * deltat)], [-r*(1-np.cos(omega * deltat))], [0]])
            increment = self.R[0, :, :]@increment

            self.P[:, i+1] = self.P[:, 0] + increment.reshape((3, ))

        #  Update rotation matix
        R = self.get_final_rotation()
        return self.P, R

    def __banking_left_flight(self):
        """Calculate an event with a bank left flight path."""
        # assert self.direction == FlightEvent.Direction.LEFT, "Banking left flight only works for LEFT direction"
        g = 9.81                                     # Gravity constant
        r = self.velocity.as_meters_per_second()**2/(g*np.tan(abs(self.theta))
                                                     )  # Turning radius caused by turn
        omega = g*np.tan(abs(self.theta)) / \
            self.velocity.as_meters_per_second()   # Angular velocity
        delta_phi = omega*self.duration()       # Rotation caused by turn

        self.set_R_by_delta_course(delta_phi)  # Update R with delta_phi

        self.P[:, 0] = self.initial_position.reshape((3,))
        for i in range(0, self.N-1):
            deltat = self.dt*(i+1)
            increment = np.array(
                [[r*np.sin(omega * deltat)], [r*(1-np.cos(omega * deltat))], [0]]).reshape((3,))
            increment = self.R[0, :, :]@increment
            self.P[:, i+1] = self.P[:, 0] + increment

        R = self.get_final_rotation()
        return self.P, R

    def __ascend_flight(self):
        """Calculate an event with a ascend flight path."""
        self.P[:, 0] = self.initial_position.reshape((3,))

        v = self.velocity.as_meters_per_second()

        angle = np.arcsin(self.delta_elevation.as_meters() /
                          ((self.duration()) * v))
        step = [
            np.cos(angle) * v * self.dt,
            0,
            np.sin(angle) * v * self.dt]

        for i in range(0, self.N-1):
            self.P[:, i+1] = self.P[:, i] + self.R[0, :, :]@step

        R = self.get_final_rotation()
        return self.P, R

    def __descend_flight(self):
        """Calculate an event with a descend flight path."""
        return self.__ascend_flight()

    __generators = {
        Direction.NONE: __straight_flight,
        Direction.RIGHT: __bank_right_flight,
        Direction.LEFT: __banking_left_flight,
        Direction.UP: __ascend_flight,
        Direction.DOWN: __descend_flight
    }

    def __init__(self,
                 start_time: int,
                 end_time: int,
                 velocity: Velocity = Velocity(0),
                 direction: Direction = Direction.NONE,
                 turntype: TurnType = TurnType.NONE,
                 addon: AddOn = AddOn(AddOn.Option.NONE),
                 theta: float = 0.0, etype: Type = Type.BY_DURATION,
                 delta_elevation: Distance = Distance(0),
                 delta_velocity: Velocity = Velocity(0),
                 isActive: bool = True,
                 R: np.ndarray | None = None,
                 dt: float = DEFAULT_DT
                 ):
        """
        Initializes a FlightEvent object with the given parameters.

        Args:
            start_time (int): The start time of the flight event.
            end_time (int): The end time of the flight event.
            velocity (Velocity): The velocity of the flight event. Can be a scalar or a 3x1 vector.
            Defaults to Velocity(0).
            direction (FlightEvent.Direction): The direction of the flight event.
            Defaults to FlightEvent.Direction.NONE.
            addon (FlightEvent.AddOn, optional): The add-on option for the flight event.
            Defaults to FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE).
            theta (float, optional): The banking angle, in radians, for the flight event.
            Must be between 0 and 60. Defaults to 0.0.
            etype (FlightEvent.Type, optional): The type of the flight event. Defaults to FlightEvent.Type.BY_DURATION.
            delta_elevation (int, optional): The elevation change for the flight event. Defaults to 0.
            delta_velocity (Velocity, optional): The velocity change for the flight event. Defaults to Velocity(0).
            R (np.ndarray | None, optional): The rotation matrix for the flight event. Defaults to None.
            isActive (bool, optional): Whether the flight event is active. Defaults to True.
            dt (float, optional): The time step for the flight event. Defaults to FlightEvent.DEFAULT_DT.

        Raises:
            AssertionError: If the banking angle is not between 0 and 1, or if the start and end times are the same.
            ValueError: If the velocity is not positive
            ValueError: If the banking angle is 0 for turning flight event`s.
        """

        # assert generator is not None, "Generator must not be None."
        assert start_time != end_time, "Start and end time must not be the same."
        assert start_time < end_time, "Start time must be less than end time."

        # Time and step settings
        self.start_time = start_time
        self.end_time = end_time
        self.dt = dt
        self.etype = etype
        self.N = int((self.duration()/self.dt) + 1)

        self.velocity = velocity
        v = self.velocity.as_meters_per_second()

        if direction is (self.Direction.LEFT or self.Direction.RIGHT) and theta == 0.0:
            raise ValueError(
                "Banking angle must be greater than 0 for turning flight events.")

        self.turntype = turntype
        self.theta = theta    # Banking angle

        self.initial_position = np.zeros((3, 1))
        self.isActive = isActive          # State of FE
        self.direction = direction
        self.addon = addon
        self.delta_elevation = delta_elevation
        self.delta_velocity = delta_velocity
        self.acceleration = Acceleration(0)

        # Matrices for each timestep
        self.T = np.linspace(self.start_time, self.end_time, self.N)

        self.R = np.zeros((self.N, 3, 3))
        self.P = np.zeros((3, self.N))
        self.A = np.zeros((3, self.N))
        self.V = np.zeros((3, self.N))
        self.R[:, :, :] = np.eye(3)
        # Set initial R
        if R is not None and R.shape == (3, 3):
            self.set_initial_rotation(R)

        # Generator can set a action for the flight path
        self.generator = self.__generators[self.direction]

        # assert generator is not None, "Generator must not be None."
        if turntype == self.TurnType.BANK:
            assert 0 <= theta <= 60, "Banking angle must be between 0 and 60 degrees."
        elif turntype == self.TurnType.NONE:
            assert theta == 0.0, "Banking angle must be 0 for straight flight events."
        assert start_time != end_time, "Start and end time must not be the same."
        assert start_time < end_time, "Start time must be less than end time."

    def get_theta(self):
        g = 9.81
        if self.turntype == FlightEvent.TurnType.COURSE:
            course_diff = self.theta/(self.end_time - self.start_time)
            self.theta = np.arctan((
                self.velocity.as_meters_per_second()*course_diff)/g)
        self.limit_theta()

    def get_course_change(self) -> float:
        g = 9.81
        course_diff = (g*np.tan(self.theta))/(self.velocity.as_meters_per_second())
        return course_diff * (self.end_time - self.start_time)
        

    def limit_theta(self):
        assert 0 <= math.degrees(self.theta) <= 60, "Banking angle must be between 0 and 60 degrees."

    def set_initial_position(self, x):
        """Set the initial position of the flight event."""
        assert x.shape == (3, 1)
        self.initial_position = x

    def set_direction(self, direction: Direction):
        '''Changes direction enum and associated generator function of FlightEvent'''
        self.direction = direction
        self.generator = self.__generators[self.direction]

    def set_initial_rotation(self, R: np.ndarray):
        """ Sets initial rotitaion R at t = start time of event"""
        assert R.shape == (3, 3)
        self.R[0, :, :] = R

    def set_R(self, R: np.ndarray):
        """Set rotation R for each timestep across event to the same R"""
        assert R.shape == (3, 3)
        for i in range(0, self.N):
            self.R[i, :, :] = R[:, :]

    def get_data_at_point(self, pos: np.ndarray | QgsPoint) -> PositionData | None:
        """
        Get the position data at a given position.

        Args:
            pos (np.ndarray): The position at which to get the position data.
        Returns:
            PositionData: The position data at the given position.
            None: If the position is not within the flight event.
        """

        if isinstance(pos, QgsPoint):
            pos = np.array(
                [
                    pos.x(),
                    pos.y()
                ]
            )
        assert pos.shape == (2, )

        # Calculate distances from pos to all points in self.P
        # self.P is shape (3, N), so we take only the first 2 rows (X, Y)
        # pos[:2] takes only X, Y from the input position
        distances = np.linalg.norm(self.P[:2, :].T - pos, axis=1)

        # Find the index of the closest point
        closest_index = np.argmin(distances)

        max_distance = 50.0
        if distances[closest_index] > max_distance:
            return None

        # Return data for the closest point
        # Extract velocity and acceleration for the closest point
        # self.V and self.A are shape (3, N), so we want column closest_index
        v_vector = self.V[:, closest_index]  # 3D velocity vector
        a_vector = self.A[:, closest_index]  # 3D acceleration vector

        v_ms = Velocity(v_vector[0], Velocity.Unit.MS)
        a_ms = Acceleration(a_vector[0], Acceleration.Unit.MS2)

        match self.velocity.unit:
            case Velocity.Unit.MS:
                v_ms = Velocity(
                    v_ms.as_meters_per_second(),
                    Velocity.Unit.MS
                )
                a_ms = Acceleration(
                    a_ms.as_meters_per_second_squared(),
                    Acceleration.Unit.MS2
                )
            case Velocity.Unit.KPH:
                v_ms = Velocity(
                    v_ms.as_kilometers_per_hour(),
                    Velocity.Unit.KPH
                )
                a_ms = Acceleration(
                    a_ms.as_meters_per_second_squared()/1000,
                    Acceleration.Unit.MS2
                )
            case Velocity.Unit.KNOTS:
                v_ms = Velocity(v_ms.as_knots(), Velocity.Unit.KNOTS)

        return PositionData(
            self.T[closest_index],
            self.P[:, closest_index],  # Extract the 3D position vector
            self.R[closest_index, :, :],  # Extract the 3x3 rotation matrix
            v_ms,
            a_ms
        )

    def set_R_by_delta_course(self, delta_jaw: float):
        """Sets Rot for each timestep through a delta course angle"""
        delta_jaw_per_dt = delta_jaw/(self.N-1)
        for i in range(0, self.N-1):
            self.R[i+1, :,
                   :] = rotationMatrix(delta_jaw_per_dt)@self.R[i, :, :]

    def get_R_at_t(self, time: float) -> np.ndarray | None:
        """Gets the rotation at a given time t.

        Returns None if time is outside of domain
        Args:
            time (float): The time from which we want the rotation
        Note:
            Return None if we are outside of time domain and if we are
            in between time steps.
        """
        if not self.isInTimeDomain(time):
            # Outside of events time domain
            return None

        row = np.where(abs(self.T-time) < 1E-10)
        if len(row[0]) == 0:
            # No result found
            return None
        ret = self.R[row].reshape((3, 3))
        return ret

    def get_initial_rotation(self) -> np.ndarray:
        """Gets initial rotation of FlightEvent"""
        return self.R[0, :, :]

    def get_final_rotation(self) -> np.ndarray:
        """Gets final rotation of FlightEvent"""
        return self.R[-1, :, :]
    def set_end_time(self, new_end_time):
        assert self.start_time != new_end_time, "Start and end time must not be the same."
        assert self.start_time < new_end_time, "Start time must be less than end time."
        self.end_time = new_end_time
        self.N = int((self.duration()/self.dt) + 1)

    def end_velocity(self) -> Velocity:
        """Return calculated end velocity."""
        return self.velocity + self.delta_velocity

    def end_acceleration(self) -> np.ndarray:
        """Return calculated end acceleration."""
        return self.A[-1, :]

    def duration(self):
        """
        Returns the duration of the flight event.
        Returns:
            The duration of the flight event.
        """
        return self.end_time - self.start_time

    def length(self) -> float:
        """
        Returns the length
        Returns:
            The length of the flight event.
        """
        return self.as_linestring().length3D()

    def isInPositiveTimeDomain(self):
        """Return True if the flight event is in the positive time domain."""
        return self.start_time >= 0 and self.end_time > 0

    def isInTimeDomain(self, time: float):
        """Return True if the flight event is in the time domain of the event"""
        return self.start_time <= time and self.end_time >= time

    def isT0(self):
        """Return True if the flight event starts at time zero."""
        return self.start_time == 0 and self.end_time == 0

    def overlaps_t0(self):
        """Return True if the flight event overlaps with time zero."""
        return self.start_time < 0 and self.end_time > 0

    def render_function(self):
        """
        Renders the flight event using the specified generator function.

        Returns:
            The result of calling the generator function with the current FlightEvent instance.
        """
        return self.generator(self)

    def as_linestring(self) -> QgsLineString:
        """
        Returns a LineString object representing the flight path of the FlightEvent.

        Returns:
            A LineString object representing the flight path of the FlightEvent.
        """
        line = QgsLineString()
        x, _ = self.render_function()
        for point in x.T:
            line.addVertex(QgsPoint(point[0], point[1], point[2]))
        return line

    def load_factor(self) -> np.ndarray:
        '''
        A function that calculates the load factor, i.e. the force in terms of number of g's, 
        experienced by the pilot.

        Calculates g-force experienced in x
            -x-direction: When accelerating/deccelerating
            -z-direction: Default 1, and higher due to banked flight

        Returns: Unitless load factor
        '''
        load_factor = np.zeros((3, 1))
        a = self.delta_velocity.as_meters_per_second()/self.duration()
        g = 9.81

        # No turn, g-force only expericend by acceleration
        if self.theta == 0:
            load_factor = np.array([
                [a/g],
                [0],
                [1]])
            if a == 0:
                load_factor[0][0] = 0.0
            return load_factor

        load_factor = np.array([
            [0],
            [0],
            [1/np.cos(self.theta)]])
        return load_factor

    def render_addon(self) -> QgsGeometry | None:
        '''
        Returns: QgsGeometry|None 
            Gives a QgsGeometry with addon lines based on `AddOn.Option`
            If `AddOn.Option.None`, None is returned
        '''
        if self.addon == self.AddOn.Option.NONE:
            # Do nothing
            return None

        addon_lines = QgsGeometry(self.as_linestring())
        if self.addon.option == self.AddOn.Option.CORRIDOR:
            # Makes parallel lines to the original line
            line = QgsGeometry(self.as_linestring())
            for i in range(self.addon.count):
                right_offset = line.offsetCurve(
                    self.addon.width()*(i+1), 1, Qgis.JoinStyle.Round, 1)
                addon_lines.addPartGeometry(right_offset)
                left_offset = line.offsetCurve(-self.addon.width()
                                               * (i+1), 1, Qgis.JoinStyle.Round, 1)
                addon_lines.addPartGeometry(left_offset)

        elif self.addon.option == self.AddOn.Option.SUN_FEATHER:
            # Makes a copy of line and rotates it 10 degrees for every count input
            # given by user
            # TODO: Degree input from user?
            line = QgsGeometry(self.as_linestring())
            original_theta = self.theta
            original_direction = self.direction
            delta_theta = self.addon.width()
            for i in range(self.addon.count):
                # For straight events, make banked turns
                if original_direction == self.Direction.NONE:
                    self.theta = (i+1)*np.radians(delta_theta)
                    self.set_direction(self.Direction.RIGHT)
                    addon_lines.addPart(
                        self.as_linestring(), Qgis.GeometryType.Line)
                    self.set_direction(self.Direction.LEFT)
                    addon_lines.addPart(
                        self.as_linestring(), Qgis.GeometryType.Line)
                # For turns, increase/decrease banking angle or make a stright segment
                elif original_direction == self.Direction.LEFT or original_direction == self.Direction.RIGHT:
                    self.theta = original_theta + (i+1)*np.radians(delta_theta)
                    addon_lines.addPart(
                        self.as_linestring(), Qgis.GeometryType.Line)

                    decreasing_theta = original_theta - \
                        (i+1)*np.radians(delta_theta)
                    if decreasing_theta > 0:
                        self.theta = decreasing_theta
                        addon_lines.addPart(
                            self.as_linestring(), Qgis.GeometryType.Line)
                    elif decreasing_theta == 0:
                        self.set_direction(self.Direction.NONE)
                        self.theta = 0
                        addon_lines.addPart(
                            self.as_linestring(), Qgis.GeometryType.Line)
                    elif decreasing_theta < 0:
                        if original_direction == self.Direction.LEFT:
                            self.set_direction(self.Direction.RIGHT)
                        elif original_direction == self.Direction.RIGHT:
                            self.set_direction(self.Direction.LEFT)
                        self.theta = abs(decreasing_theta)
                        addon_lines.addPart(
                            self.as_linestring(), Qgis.GeometryType.Line)
                # Reset variables
                self.theta = original_theta
                self.set_direction(original_direction)

        elif self.addon.option == self.AddOn.Option.DELAY_TURN:
            # Delays the turn by starting addon.width meters before/after the initial turning point
            # Makes a copy of original line and moves it
            # TODO: Find a way to connect lines when initial posstions are moved without loosing
            #       time conservation
            # TODO: Add time as input for delay and correlate to distance trhough velocity
            
            #NEW IMPLEMENTATION USING ARRAYS ALL THE WAY 
            # ---------------------------------------------------------------------------------------
            
            # Make the total array for the main line, plus addon lines
            # Stack position vectors so each total position vector is 3*N,
            # and have the columns as representing the delay lines and the main line 
            # Take into accont extenstion of time due to delay of turn
            # The array will be on the format
            # --         --
            # | c         |
            # | c c       |
            # | c c C s s |
            # | c c C c s |
            # | c c C c c |
            # |   c C c c |
            # |     C c c |
            # |       c c |
            # --         -- 
            # were each c is a vector on the format c = [c_x, c_y, c_z]^T
            if self.direction == self.Direction.LEFT or self.direction == self.Direction.RIGHT:
                offset = 0.0
                for i in range(self.addon.count):

                    original_initial_position = self.initial_position
                    offset = (i+1)*self.addon.width() * \
                        self.velocity.as_meters_per_second()
                    self.initial_position = original_initial_position + \
                        self.R@np.array([[offset], [0], [0]])
                    addon_lines.addPart(
                        self.as_linestring(), QgsWkbTypes.LineGeometry)

                    self.initial_position = original_initial_position + \
                        self.R@np.array([[-offset], [0], [0]])
                    addon_lines.addPart(
                        self.as_linestring(), QgsWkbTypes.LineGeometry)

                    # Reset variables for next loop
                    self.initial_position = original_initial_position

                offset_arr = self.R@np.array(
                    [[self.addon.count*offset], [0], [0]])
                start_pos = self.initial_position - offset_arr
                end_pos = self.initial_position + offset_arr
                addon_lines.addPartGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(
                    start_pos[0][0], start_pos[1][0]), QgsPointXY(end_pos[0][0], end_pos[1][0])]))
        return addon_lines

        time_lines = QgsGeometry()
        return (addon_lines, time_lines)

    def subsets(self, event: 'FlightEvent'):
        """
        Returns True if the current FlightEvent constitutes a subset of the provided FlightEvent.

        Args:
            event (FlightEvent): The FlightEvent to compare.

        Returns:
            bool: True if the current FlightEvent constitutes a subset of the provided FlightEvent time range,
            False otherwise.
        """

        return abs(self.start_time) >= abs(event.start_time) and abs(self.end_time) <= abs(event.end_time)

    def strictly_subsets(self, event: 'FlightEvent'):
        """
        Returns True if the current FlightEvent intersects with the provided FlightEvent.

        Args:
            event (FlightEvent): The FlightEvent to compare.
        """
        return abs(self.start_time) > abs(event.start_time) and abs(self.end_time) < abs(event.end_time)

    def initiates(self, event: 'FlightEvent'):
        """
        Returns True if the current FlightEvent starts at the same time as the provided FlightEvent.

        Args:
            event (FlightEvent): The FlightEvent to compare.

        Returns:
            bool: True if the current FlightEvent starts at the same time as the provided FlightEvent, False otherwise.
        """

        return abs(self.start_time) == abs(event.start_time)

    def concludes(self, event: 'FlightEvent') -> bool:
        """
        Returns True if the current FlightEvent ends at the same time as the provided FlightEvent.
        Args:
            event (FlightEvent): The FlightEvent to compare.

        Returns:
            bool: True if the current FlightEvent ends at the same time as the provided FlightEvent, False otherwise.
        """
        return abs(self.end_time) == abs(event.end_time)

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
        return self.end_time <= event.start_time

    def strictly_preceedes(self, event: 'FlightEvent') -> bool:
        """
        Returns True if the current FlightEvent starts before the provided FlightEvent.
        Args:
            event (FlightEvent): The FlightEvent to compare.
        Returns:
            bool: True if the current FlightEvent starts before the provided FlightEvent, False otherwise.
        """
        return self.end_time < event.start_time

    def succeeds(self, event: 'FlightEvent') -> bool:
        """
        Returns True if the current FlightEvent starts after the provided FlightEvent.
        Args:
            event (FlightEvent): The FlightEvent to compare.
        Returns:
            bool: True if the current FlightEvent starts after the provided FlightEvent, False otherwise.
        """

        return self.start_time >= event.end_time

    def strictly_succeeds(self, event: 'FlightEvent') -> bool:
        """
        Returns True if the current FlightEvent starts after the provided FlightEvent.
        Args:
            event (FlightEvent): The FlightEvent to compare.
        Returns:
            bool: True if the current FlightEvent starts after the provided FlightEvent, False otherwise.
        """
        return self.start_time > event.end_time

    def to_dict(self) -> dict:
        """
        Returns a dictionary representation of the FlightEvent object.
        """
        return {
            'start_time': self.start_time,
            'end_time': self.end_time,
            'velocity': self.velocity.to_dict(),
            'direction': int(self.direction),
            'turntype': int(self.turntype),
            'addon': self.addon.to_dict(),
            'theta': self.theta,
            'etype': int(self.etype),
            'delta_elevation': self.delta_elevation.to_dict(),
            'delta_velocity': self.delta_velocity.to_dict(),
            'isActive': self.isActive,
            "R": self.get_initial_rotation().tolist(),
            'dt': self.dt
        }

    @classmethod
    def from_dict(cls, json_data: dict) -> 'FlightEvent':
        """
        Creates a FlightEvent object from a JSON dictionary.
        Args:
            json_data (dict): A dictionary containing the JSON data for the FlightEvent.
        """
        assert all(key in json_data for key in ['start_time', 'end_time'])

        return FlightEvent(
            int(json_data['start_time']),
            int(json_data['end_time']),
            velocity=Velocity.from_dict(
                json_data['velocity']) if 'velocity' in json_data else Velocity(0),
            direction=json_data['direction'] if 'direction' in json_data else FlightEvent.Direction.NONE,
            turntype=json_data['turntype'] if 'direction' in json_data else FlightEvent.TurnType.NONE,
            addon=FlightEvent.AddOn.from_dict(
                json_data['addon']) if 'addon' in json_data else FlightEvent.AddOn(FlightEvent.AddOn.Option.NONE),
            theta=float(json_data['theta']) if 'theta' in json_data else 0,
            etype=json_data['etype'] if 'etype' in json_data else FlightEvent.Type.BY_DURATION,
            delta_elevation=Distance.from_dict(
                json_data['delta_elevation']) if 'delta_elevation' in json_data else Distance(0),
            delta_velocity=Velocity.from_dict(
                json_data['delta_velocity']) if 'delta_velocity' in json_data else Velocity(0),
            isActive=json_data['isActive'] if 'isActive' in json_data else True,
            R=np.array(json_data["R"]) if "R" in json_data else None,
            dt=json_data['dt'] if 'dt' in json_data else FlightEvent.DEFAULT_DT
        )
