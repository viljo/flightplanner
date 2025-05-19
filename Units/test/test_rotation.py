import numpy as np
from Units.Rotation import rotation_around_z_degrees, rotation_around_z, rotation_to_euler_angles, rotation_to_azimuth_degrees
from FlightPath.curve_calculations import rotationMatrix



def test_rotation_to_azimuth():
    jaw = np.arange(0,360,1)

    for j in np.nditer(jaw):
        R = rotationMatrix(np.radians(90)-np.radians(j))
        azimuth = rotation_to_azimuth_degrees(R)
        assert np.isclose(azimuth,j) 


def test_rotation_to_azimuth_R_has_pitch():
    """ Test when R has multiple angle dependencies, to check for
        general issues"""
    
    jaw = np.arange(0,360,90)
    pitch = np.arange(0,90,1)
    for j in np.nditer(jaw):
        for p in np.nditer(pitch):
            R = rotationMatrix(np.radians(90)-np.radians(j), np.radians(p))
            azimuth = rotation_to_azimuth_degrees(R)
            assert np.isclose(azimuth,j)
            

def test_rotation_to_euler_angles_yaw_angle():
    jaw = np.radians(0)
    R = rotationMatrix(jaw)

    angles = rotation_to_euler_angles(R)

    assert angles.shape == (2,3)
    expected = np.array([[0,0,0],[-np.pi,np.pi,-np.pi]])
    assert np.allclose(angles, expected)


def test_rotation_to_euler_angles_yaw_angle_90():
    jaw = np.radians(90)
    R = rotationMatrix(jaw)

    angles = rotation_to_euler_angles(R)

    assert angles.shape == (2,3)
    expected = np.array([[0,0,np.pi/2],[-np.pi,np.pi,-np.pi]])
    assert np.allclose(angles, expected)

