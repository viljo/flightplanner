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

    if np.abs(array[2, 0]) > 0.99999:
        # Near gimbal lock
        heading = np.arctan2(array[1, 2], array[0, 2])
    else:
        heading = np.arctan2(array[1, 0], array[0, 0])

    return heading
