from qgis.core import QgsCurve, QgsLineString, QgsPoint
from .CurveParameters import CurveParameters, CurveDirection
import catmullrom
import math

def calculate_control_point(p0, p2, banking_angle, curvature_radius=100):
    """
    Calculate the control point (P1) based on the start (P0), end point (P2),
    banking banking_angle, and curvature radius.
    """
    # Midpoint between P0 and P2
    mid_x = (p0.x() + p2.x()) / 2
    mid_y = (p0.y() + p2.y()) / 2
    
    # Direction of the line from P0 to P2
    dx = p2.x() - p0.x()
    dy = p2.y() - p0.y()
    
    # Length of the line between P0 and P2
    length = math.sqrt(dx**2 + dy**2)
    
    # Normalized direction vector (perpendicular to P0-P2 line)
    normal_x = -dy / length
    normal_y = dx / length
    
    # Convert banking banking_angle to radians
    banking_angle_radians = math.radians(banking_angle)
    
    # Calculate the control point offset (using curvature radius and banking banking_angle)
    offset = math.tan(banking_angle_radians) * length / 2
    
    # Control point (P1) will be placed perpendicular to the P0-P2 line, offset by 'offset'
    control_x = mid_x + normal_x * offset
    control_y = mid_y + normal_y * offset
    
    return QgsPoint(control_x, control_y)

def calculate_end_point(start_point: QgsPoint, cd: CurveParameters) -> tuple[QgsPoint, float]:
    """
    Calculate the end point of a segment based on the start point and CurveData.

    Parameters:
    start_point (QgsPoint): The start point of the segment.
    cd (CurveData): The curve data containing speed, duration, banking angle, and heading.

    Returns:
    QgsPoint: The calculated end point of the segment.

    float: The new heading after the curve.
    """
    new_heading = cd.heading
    if cd.direction == CurveDirection.NONE:
        # Straight line
        end_x = start_point.x() + cd.length() * math.cos(new_heading)
        end_y = start_point.y() + cd.length() * math.sin(new_heading)
    else:
        radius = cd.radius()  # radius of curvature
        delta_phi = cd.delta_phi()

        if cd.direction == CurveDirection.LEFT:
            new_heading = cd.heading + delta_phi
            end_x = start_point.x() - radius * (math.sin(cd.heading) + math.sin(new_heading))
            end_y = start_point.y() + radius * (math.cos(cd.heading) - math.cos(new_heading))
        else:
            new_heading = cd.heading - delta_phi
            end_x = start_point.x() + radius * (math.sin(cd.heading) + math.sin(new_heading))
            end_y = start_point.y() - radius * (math.cos(cd.heading) - math.cos(new_heading))

    new_heading = (new_heading + 2 * math.pi) % (2 * math.pi)  # Normalize to [0, 2*pi)

    return QgsPoint(end_x, end_y), new_heading
    
def calculate_curve(start_point: QgsPoint, cd: CurveParameters) -> tuple[QgsCurve, float]:
    """
    Calculate the curve of a segment based on the start point and CurveData.
    Parameters:
    start_point (QgsPoint): The start point of the segment.
    cd (CurveData): The curve data containing speed, duration, banking angle, and heading.

    Returns:
    QgsCurve: The calculated curve of the segment.

    float: The new heading after the curve.
    """
    # Create the curve
    assert cd.speed > 0, "Speed must be positive."
    end_point, new_heading = calculate_end_point(start_point, cd)
    if cd.direction == CurveDirection.NONE:
        curve = QgsLineString([start_point, end_point])
    else:
        control_point = calculate_control_point(start_point, end_point, math.degrees(cd.banking_angle))
        curve = QgsLineString(catmullrom.catmull_rom_spline([start_point, control_point, end_point], 5, 0.5))

    return curve, new_heading
