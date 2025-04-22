from dataclasses import dataclass, field
import numpy as np
from Units.Acceleration import Acceleration
from Units.Position import Position
from Units.Velocity import Velocity


@dataclass(frozen=True)
class PositionParameters():
    position: Position
    rotation: np.ndarray
    acceleration: Acceleration
    velocity: Velocity

    @classmethod
    def from_numpy(cls, pos: np.ndarray, rotation: np.ndarray, acc: np.ndarray, velocity: float):
        assert acc.shape == (
            3, 1), f"Acceleration vector has shape {acc.shape}, but 3x1 is required"
        assert pos.shape == (
            3, 1), f"Position matrix has shape {pos.shape}, but 3x1 is required"
        assert rotation.shape == (
            3, 3), f"Rotation matrix has shape {rotation.shape}, but 3x3 is required"

        assert velocity != 0, "Velocity must not be zero"
        return cls(Position.from_ndarray(pos), rotation, Acceleration(0),  Velocity(velocity))
