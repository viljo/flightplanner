import numpy as np

def rotationMatixAroundZaxis(theta: float | None, inclination : float | None = None) -> np.ndarray:
    """
        Generates a 3x3 rotation matrix around the Z-axis.
        
        Args:
            theta (float | None): The angle of rotation around the Z-axis in radians. If `None`, returns the identity matrix.
            inclination (float | None, optional): The angle of inclination in radians. If `None`, only the heading rotation is applied.
        
        Returns:
            np.ndarray: A 3x3 rotation matrix.
    """
        

    if theta is None or theta == 0:
        return np.eye(3)
    heading_matrix = np.array([[np.cos(theta), -np.sin(theta), 0],
                 [np.sin(theta), np.cos(theta), 0],
                 [0            , 0            , 1]])
    if inclination is None or inclination == 0:
        return heading_matrix

    inclination_matrix = np.array([
                [np.cos(inclination), 0, np.sin(inclination)],
                [0, 1, 0],
                [-np.sin(inclination), 0, np.cos(inclination)]
            ])

    # Combine rotations (matrix multiplication)
    R = np.matmul(inclination_matrix, heading_matrix)
    return R
