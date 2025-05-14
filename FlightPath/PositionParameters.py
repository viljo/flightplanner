from dataclasses import dataclass
import numpy as np
from Units.Acceleration import Acceleration
from Units.Velocity import Velocity


@dataclass()
class PositionParameters():
    position: np.ndarray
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
        return cls(pos, rotation, Acceleration(0),  Velocity(velocity))

    @classmethod
    def from_dict(cls, data: dict):
        assert ["position", "rotation", "velocity"] == list(
            data.keys()), "Data must contain position, rotation, and velocity"
        return cls(np.array(data["position"]), np.array(data["rotation"]), Acceleration(0), Velocity(data["velocity"]))

    def to_dict(self):
        return {
            "position": self.position.tolist(),
            "rotation": self.rotation.tolist(),
            "velocity": self.velocity.to_dict(),
        }
