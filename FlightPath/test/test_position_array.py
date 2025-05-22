import numpy as np
import pytest
from FlightPath.PositionArray import PositionArray


def test_position_array():
    # Example usage
    size = 10000  # Number of data points
    positions = PositionArray(size)

    # For example, set the first record
    data = (
        1.0,
        np.zeros((3, 1)),
        np.zeros((3, 1)),
        np.zeros((3, 1)),
        np.eye(3)
    )

    assert len(positions) == 0

    positions[500] = data
    positions[500] = data
    assert len(positions) == 1

    positions.append(
        (
            2.0,
            np.zeros((3, 1)),
            np.zeros((3, 1)),
            np.zeros((3, 1)),
            np.eye(3)
        )
    )

    assert positions.r.shape == (2, 3, 3)
    assert len(positions) == 2
    assert np.allclose(positions[500].r, np.eye(3))
    assert np.allclose(positions.r, np.array([np.eye(3), np.eye(3)]))

    assert np.allclose(positions.r[0], np.eye(3))

    with pytest.raises(IndexError):
        positions[-3]

    assert positions[501].t == 2.0

    assert positions.find_first('t', 2.0) == positions[501]
    assert positions.find_first('r', np.eye(3)) == positions[500]

    with pytest.raises(ValueError):
        positions.find_first('invalid_field', 0)

    positions.append(
        PositionArray(
            [
                (
                    3.0,
                    np.array([[0], [0], [0]]),
                    np.array([[0], [0], [0]]),
                    np.array([[0], [0], [0]]),
                    np.eye(3)
                ),
                (
                    3.0,
                    np.array([[0], [0], [0]]),
                    np.array([[0], [0], [0]]),
                    np.array([[0], [0], [0]]),
                    np.eye(3)
                )
            ]
        )
    )

    positions.prepend(
        PositionArray(
            [
                (
                    0.0,
                    np.array([[0], [0], [0]]),
                    np.array([[0], [0], [0]]),
                    np.array([[0], [0], [0]]),
                    np.eye(3)
                ),
                (
                    0.0,
                    np.array([[0], [0], [0]]),
                    np.array([[0], [0], [0]]),
                    np.array([[0], [0], [0]]),
                    np.eye(3)
                )
            ]
        )
    )
    assert len(positions) == 6
