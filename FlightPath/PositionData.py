from dataclasses import dataclass

import numpy as np

from Units.Acceleration import Acceleration
from Units.Velocity import Velocity


@dataclass
class PositionData:
    """A class to represent position data."""
    t: float
    pos: np.ndarray
    rotation: np.ndarray
    velocity: Velocity
    acceleration: Acceleration
