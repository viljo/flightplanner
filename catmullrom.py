import math
from qgis.core import QgsPoint


def catmull_rom_spline(points, segments=100, alpha=0.75):
    """
    Calculate a smooth Catmull-Rom spline that passes through all waypoints.

    `points` is a list of QgsPoint control points.
    `segments` is the number of points to calculate per segment.
    `alpha` controls the curve tension (0 for linear, 1 for a tight curve).
    """
    if len(points) < 2:
        return []

    spline_points = []

    for i in range(len(points) - 1):
        p0 = points[max(i - 1, 0)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]

        segment_points = calculate_catmull_rom_segment(p0, p1, p2, p3, segments, alpha)
        spline_points.extend(segment_points)

    return spline_points


def calculate_catmull_rom_segment(p0, p1, p2, p3, segments, alpha):
    """
    Calculate the Catmull-Rom spline between four points.

    p0, p1, p2, p3 are the control points.
    `segments` defines how many points to calculate for this segment.
    `alpha` controls the tension of the curve.
    """
    result = []
    for t in range(segments + 1):
        t_normalized = t / segments
        result.append(catmull_rom_point(p0, p1, p2, p3, t_normalized, alpha))

    return result


def catmull_rom_point(p0, p1, p2, p3, t, alpha):
    """
    Calculate a single point on a Catmull-Rom spline segment.

    p0, p1, p2, p3 are the control points.
    t is the parameter (0 <= t <= 1).
    alpha controls the tension.
    """
    # Calculate t^2 and t^3 for the cubic equation
    t2 = t * t
    t3 = t2 * t

    # Define tension values (alpha can be varied to adjust smoothness)
    alpha_2 = alpha * alpha

    # Tangents
    m1x = alpha_2 * (p2.x() - p0.x())
    m1y = alpha_2 * (p2.y() - p0.y())

    m2x = alpha_2 * (p3.x() - p1.x())
    m2y = alpha_2 * (p3.y() - p1.y())

    # Catmull-Rom spline basis functions
    a = 2 * p1.x() - 2 * p2.x() + m1x + m2x
    b = -3 * p1.x() + 3 * p2.x() - 2 * m1x - m2x
    c = m1x
    d = p1.x()

    e = 2 * p1.y() - 2 * p2.y() + m1y + m2y
    f = -3 * p1.y() + 3 * p2.y() - 2 * m1y - m2y
    g = m1y
    h = p1.y()

    # Calculate the new x and y position
    x = a * t3 + b * t2 + c * t + d
    y = e * t3 + f * t2 + g * t + h

    return QgsPoint(x, y)
