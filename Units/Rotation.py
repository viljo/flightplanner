import numpy as np


def rotation_to_degrees(array: np.ndarray) -> float:
    """
    Convert a numpy array to degrees.
    """
    return np.degrees(rotation_to_radians(array))


def rotation_to_radians(array: np.ndarray) -> float:
    """
    Convert a numpy array to radians.
    """
    assert array.shape == (3, 3), "Array must be a 3x3 matrix."
    return np.arccos(array[0, 0])
