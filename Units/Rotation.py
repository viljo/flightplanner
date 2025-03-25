import numpy as np


def ndarray_to_degrees(array: np.ndarray) -> float:
    """
    Convert a numpy array to degrees.
    """
    return np.degrees(np.arctan2(array[1], array[0]))


def ndarray_to_radians(array: np.ndarray) -> float:
    """
    Convert a numpy array to radians.
    """
    return np.arctan2(array[0, 1], array[1, 1])
