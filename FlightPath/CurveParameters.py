import math
from enum import IntEnum

class CurveDirection(IntEnum):
    NONE = 0
    LEFT = 1
    RIGHT = 2

class CurveParameters():
    """
    Store curve data.

    Parameters:
    speed (float): The speed of the aircraft.
    start_time (int): The start time of the curve.
    duration (int): The duration of the curve.
    banking_angle (float): The banking angle of the curve in degrees, but converted to radians internally.
    direction (CurveDirection): The direction of the curve.
    heading (float): The heading of the curve in radians.
    """
    def __init__(self, speed: float, start_time: int, duration:int, banking_angle: float, direction: CurveDirection, heading: float):
        assert 0 <= speed < 150.0, f"Speed ({speed})must be in [0..150.0]"
        assert start_time >= 0, "Start time must be grater than, or equal to, zero"
        assert duration > 0, "Duration must be greater than zero"
        assert 0 <= banking_angle <= 60, f"banking_angle ({banking_angle}) must be in [0..60]"
        assert 0 <= heading < 2 * math.pi, f"Heading ({heading}) must be in radians"
        self.speed = speed
        self.start_time = start_time
        self.duration = duration
        self.banking_angle = math.radians(banking_angle)
        self.heading = heading
        self.direction = direction

    def end_time(self) -> int:
        """Calculate the end time of the curve."""
        return self.start_time + self.duration
    
    def radius(self):
        """Calculate the radius of curvature of the curve."""
        assert self.direction != CurveDirection.NONE, "Direction must be left or right."
        g = 9.81
        return self.speed**2 / (g * math.tan(self.banking_angle))
        
    def length(self):
        """Calculate the length of the curve."""
        if self.direction == CurveDirection.NONE:
            return self.duration * self.speed
        else:
            return self.duration * self.speed / self.radius()
        
    def delta_phi(self):
        """Calculate the change in heading after the curve."""
        assert self.direction != CurveDirection.NONE, "Direction must be left or right."
        g = 9.81
        return g * math.tan(self.banking_angle) * self.duration / self.speed

    def __eq__(self, other):
        """Check if two CurveData objects are equal."""
        if not isinstance(other, CurveParameters):
            return False
        
        return (self.speed == other.speed and
                self.start_time == other.start_time and
                self.duration == other.duration and
                self.banking_angle == other.banking_angle and
                self.direction == other.direction and
                self.heading == other.heading)

    def __repr__(self):
        return (f"CurveData(speed={self.speed}, start_time={self.start_time}, duration={self.duration}, "
                f"banking_angle={math.degrees(self.banking_angle)}, dir={self.direction}, heading={math.degrees(self.heading)})")

