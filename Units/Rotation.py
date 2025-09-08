import numpy as np


def rotation_around_z_degrees(R: np.ndarray) -> float:
    """
    Convert a roataion matrix R the euler angle about the z-axis in degrees.
    Args:
        R (nd.array): 3by3 rotation matrix R = R_z(jaw_angle)R_y(pitch_angle)
    Returns:
            angle (float): The angle about the z-xis in radians
    """
    return np.degrees(rotation_around_z(R))


def rotation_around_z(R: np.ndarray) -> float:
    """
    Converts the rotation matrix R to the euler angle about the z-axis
    Args:
        R (nd.array): 3by3 rotation matrix R = R_z(jaw_angle)R_y(pitch_angle)
    Returns:
        angle (float): The angle about the z-xis in radians
    """
    assert R.shape == (3, 3), "R must be a 3x3 matrix."

    if np.abs(R[2, 0]) > 0.5:
        # Near gimbal lock
        heading = np.arctan2(R[1, 2], R[0, 2])
    else:
        heading = np.arctan2(R[1, 0], R[0, 0])

    return heading


def rotation_around_y_degrees(R: np.ndarray) -> float:
    """
    Convert a rotation matrix R to the euler angle about the x-axis (pitch) in degrees.
    Args:
        R (nd.array): 3x3 rotation matrix R = R_z(yaw_angle)R_y(pitch_angle)R_x(roll_angle)
    Returns:
        angle (float): The angle about the x-axis in degrees
    """
    return np.degrees(rotation_around_y(R))


def rotation_around_y(R: np.ndarray) -> float:
    """
    Converts the rotation matrix R to the euler angle about the x-axis (pitch)
    Args:
        R (nd.array): 3x3 rotation matrix R = R_z(yaw_angle)R_y(pitch_angle)R_x(roll_angle)
    Returns:
        angle (float): The angle about the x-axis in radians
    """
    assert R.shape == (3, 3), "R must be a 3x3 matrix."
    # Pitch angle (rotation around x-axis)
    # For R = Rz(alpha) Ry(beta) Rx(gamma), pitch (beta) = arcsin(-R[2,0])
    pitch = np.arcsin(-R[2, 0])
    return pitch


def rotation_to_euler_angles(R: np.ndarray) -> np.ndarray:
    """
    Convert a rotation matrix R to euler angles

    The rotation matrix has the format R = R_z(alpha)R_y(beta)R_x(gamma), i.e. an 
    intrisic rotation whose Tait-Bryan angles are:
    alpha is the yaw angle (rotation around z axis)
    beta is the pitch angle (rotation around y axis)
    gamma is the roll angle (rotation around x axis)

    Implemented according to
    https://eecs.qmul.ac.uk/~gslabaugh/publications/euler.pdf

    Args: 
        R - A general 3by3 rotation matrix 
    Returns:
        angles (nd.array(n,3)):The n possible solutions of the euler angles  
    """

    if abs(R[2, 0]) != 1:
        alpha = np.zeros((2, 1))
        beta = np.zeros((2, 1))
        gamma = np.zeros((2, 1))
        beta[0] = -np.arcsin(R[2, 0])
        beta[1] = np.pi - beta[0]
        alpha[0] = np.arctan2(R[2, 1]/np.cos(beta[0]), R[2, 2]/np.cos(beta[0]))
        alpha[1] = np.arctan2(R[2, 1]/np.cos(beta[1]), R[2, 2]/np.cos(beta[1]))
        gamma[0] = np.arctan2(R[1, 0]/np.cos(beta[0]), R[0, 0]/np.cos(beta[0]))
        gamma[1] = np.arctan2(R[2, 1]/np.cos(beta[1]), R[0, 0]/np.cos(beta[1]))
        angles = np.concatenate((alpha, beta, gamma), axis=1)
    else:
        alpha = np.zeros((1))
        beta = np.zeros((1))
        gamma = np.zeros((1))
        # alpha can be anything, set to zero
        alpha[0] = 0
        if R[2, 0] == -1:
            beta[0] = np.pi/2
            gamma[0] = alpha[0] + np.arctan2(R[0, 1], R[0, 2])
        else:
            beta[0] = -np.pi/2
            gamma[0] = -alpha[0] + np.arctan2(-R[0, 1], -R[0, 2])
        angles = np.concatenate((alpha, beta, gamma), axis=0)

    return angles


def rotation_to_azimuth_degrees(R) -> float:
    """ Gets the angle (0,360) from the y-axis clockwise from the rotation matrix R

    Args:
        R (nd.array(3,3)): The rotation matrix R
    Returns:
        azimuth (float): Rotation angle in degrees (0,360) around the z-axis. The orientationis from the
                     y-axis with positive direction towards the x-axis (left-hand orientation).    


    The rotation matrix has the format R = R_z(alpha)R_y(beta)R_x(gamma), i.e. an 
    intrisic rotation whose Tait-Bryan angles are:
    alpha is the yaw angle (rotation around z axis)
    beta is the pitch angle (rotation around y axis)
    gamma is the roll angle (rotation around x axis)
    """
    assert R.shape == (3, 3)
    # Angle from x-axis oriented towards y-axis (Euler angle)
    angle = rotation_around_z(R)
    azimuth = (2.5*np.pi-angle) % (2*np.pi)
    azimuth_deg = np.degrees(azimuth)

    return azimuth_deg
