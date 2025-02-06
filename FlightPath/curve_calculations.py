import numpy as np

def rotationMatrixAroundZaxis(angle: float | None) -> np.ndarray:
    """
    Generates a 3x3 rotation matrix around the Z-axis.
    
    Args:
        angle (float | None): 
        The angle of rotation around the Z-axis in radians. If `None`, returns the identity matrix.
    
    Returns:
        np.ndarray: A 3x3 rotation matrix.
    """
    if angle is None or angle == 0:
        return np.eye(3)
    R = np.array([[np.cos(angle), -np.sin(angle), 0],
                 [np.sin(angle), np.cos(angle), 0],
                 [0            , 0            , 1]])
    return R

def rotationMatrixAroundYaxis(angle: float | None) -> np.ndarray:
    """
    Generates a 3x3 rotation matrix around the Y-axis.
    
    Args:
        angle (float | None, optional): 
        The angle of rotation in radians. If `None`, the identity matrix is returned.
    
    Returns:
        np.ndarray: A 3x3 rotation matrix.
    """

    if angle is None or angle == 0:
        return np.eye(3)
    R = np.array([
                [np.cos(angle), 0, np.sin(angle)],
                [0, 1, 0],
                [-np.sin(angle), 0, np.cos(angle)]
            ])

    return R


def rotationMatrixAroundXaxis(angle: float | None) -> np.ndarray:
    """
    Generates a 3x3 rotation matrix around the X-axis.
    
    Args:
        angle (float | None, optional):
        The angle of rotation in radians. If `None`, the identity matrix is returned.
    
    Returns:
        np.ndarray: A 3x3 rotation matrix.
    """

    if angle is None or angle == 0:
        return np.eye(3)
    R = np.array([
                [1, 0, 0],
                [0, np.cos(angle), -np.sin(angle)],
                [0, np.sin(angle), np.cos(angle)]
            ])

    return R

def general3DRotationMatix(yaw_angle: float, pitch_angle: float, roll_angle: float):
    """
    General 3D rotation matix as described by https://en.wikipedia.org/wiki/Rotation_matrix (Tait-Bryan angles)
    The return rotation matix R is R = Rz(gamma)Ry(beta)Rx(alpha) and should be applied as
    R@v where v is a [3,1] vector. 
    https://en.wikipedia.org/wiki/Euler_angles#Tait%E2%80%93Bryan_angles
    https://en.wikipedia.org/wiki/Axes_conventions

    Args: 
        yaw_angle(float): rotation around the x-axis
        pitch_angle(float): rotation around the y-axis
        roll_angle(float): rotation around the z-axis
    Returns:
        np.ndarray: A 3x3 rotation matrix.
    """
    return (rotationMatrixAroundZaxis(roll_angle)@
            rotationMatrixAroundYaxis(pitch_angle)@
            rotationMatrixAroundXaxis(yaw_angle)
            )

def rotationMatrix(theta: float | None, phi : float | None = None) -> np.ndarray:
    """
    Generates a 3x3 rotation matrix.

    Args:
        theta (float | None):
        The angle of rotation around the Z-axis in radians. If `None`, returns the identity matrix.
        phi (float | None, optional):
        The angle of inclination in radians.If `None`, only the heading rotation is applied.

    Returns:
        np.ndarray: A 3x3 rotation matrix.
    """
    return rotationMatrixAroundZaxis(theta) @ rotationMatrixAroundYaxis(phi)
