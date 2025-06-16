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
    The return rotation matix R is R = Rz(yaw)Ry(pitch)Rx(roll) and should be applied as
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
    return (rotationMatrixAroundZaxis(yaw_angle)@
            rotationMatrixAroundYaxis(pitch_angle)@
            rotationMatrixAroundXaxis(roll_angle)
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


def get_side_angle(aspect_angle:float, course_difference:float):
    """
    Calculates the side angle from the aspect angle and course difference

    Args:
        aspect_angle (float): The aspect angle in degrees [0,360) from the tail of target
        course_difference (float): The course difference in degrees [0,360) 

    Returns:
        float: The side angle in degrees [0,360), clockwise from main POV
    """

    aspect_angle = aspect_angle%360
    course_difference = course_difference%360

    side_angle = (360 - aspect_angle - course_difference)%360

    return side_angle


def get_course_difference_angle(side_angle:float, aspect_angle:float):
    """
    Calculates the side angle from the aspect angle and course difference

    Args:
        side_angle (float): The side angle in degrees [0,360) from the nose of main clockwise
        aspect_angle (float): The aspect angle in degrees [0,360) from the tail of target

    Returns:
        float: The course difference angle in degrees [0,360)
    """

    aspect_angle = aspect_angle % 360
    side_angle = side_angle % 360
    course_difference = (360 - aspect_angle - side_angle)%360

    return course_difference


def get_aspect_angle(side_angle:float, course_difference:float):
    """
    Calculates the side angle from the aspect angle and course difference

    Args:
        side_angle (float): The side angle in degrees [0,360) from the nose of main clockwise
        course_difference (float): The course difference in degrees [0,360) 

    Returns:
        float: The aspect angle in degrees [0,360)
    """

    side_angle = side_angle%360
    course_difference = course_difference%360
    aspect_angle = (360-side_angle-course_difference)%360

    return aspect_angle