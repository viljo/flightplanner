
from qgis.core import QgsCurve, QgsLineString, QgsFeature, QgsVectorLayer, QgsPoint, QgsPointXY, QgsProject, QgsTextAnnotation, QgsRendererCategory, QgsCategorizedSymbolRenderer, QgsSymbol
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtGui import QTextDocument
from qgis.PyQt.QtCore import QPointF, QSizeF
import math
import catmullrom
from enum import IntEnum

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

class TurnDirection(IntEnum):
    NONE = 0
    LEFT = 1
    RIGHT = 2

class CurveData():
    """Data class to store curve data."""
    def __init__(self, speed: float, start_time: int, duration:int, banking_angle: float, direction: TurnDirection, heading: float):
        assert 0 <= speed < 150.0, f"Speed ({speed})must be in [0..150.0]"
        assert start_time >= 0, "Start time must be grater than, or equal to, zero"
        assert duration > 0, "Duration must be greater than zero"
        assert 0 <= banking_angle <= 60, f"banking_angle ({banking_angle}) must be in [0..60]"
        assert 0 <= heading < 2 * math.pi, f"Heading ({heading}) must be in radians"
        self.speed = speed
        self.start_time = start_time
        self.duration = duration
        self.banking_angle = math.radians(banking_angle)
        self.heading = heading
        self.direction = direction

    def end_time(self) -> int:
        return self.start_time + self.duration
    
    def radius(self):
        """Calculate the radius of curvature of the curve."""
        assert self.direction != TurnDirection.NONE, "Direction must be left or right."
        g = 9.81
        return self.speed**2 / (g * math.tan(self.banking_angle))
        
    def length(self):
        """Calculate the length of the curve."""
        if self.direction == TurnDirection.NONE:
            return self.duration * self.speed
        else:
            return self.duration * self.speed / self.radius()
        
    def delta_phi(self):
        """Calculate the change in heading after the curve."""
        assert self.direction != TurnDirection.NONE, "Direction must be left or right."
        g = 9.81
        return g * math.tan(self.banking_angle) * self.duration / self.speed

    def __eq__(self, other):
        """Check if two CurveData objects are equal."""
        if not isinstance(other, CurveData):
            return False
        
        return (self.speed == other.speed and
                self.start_time == other.start_time and
                self.duration == other.duration and
                self.banking_angle == other.banking_angle and
                self.direction == other.direction and
                self.heading == other.heading)

    def __repr__(self):
        return (f"CurveData(speed={self.speed}, start_time={self.start_time}, duration={self.duration}, "
                f"banking_angle={math.degrees(self.banking_angle)}, dir={self.direction}, heading={math.degrees(self.heading)})")


def calculate_end_point(start_point: QgsPoint, cd: CurveData) -> tuple[QgsPoint, float]:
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
    if cd.direction == TurnDirection.NONE:
        # Straight line
        end_x = start_point.x() + cd.length() * math.cos(new_heading)
        end_y = start_point.y() + cd.length() * math.sin(new_heading)
    else:
        radius = cd.radius()  # radius of curvature
        delta_phi = cd.delta_phi()

        if cd.direction == TurnDirection.LEFT:
            new_heading = cd.heading + delta_phi
            end_x = start_point.x() - radius * (math.sin(cd.heading) + math.sin(new_heading))
            end_y = start_point.y() + radius * (math.cos(cd.heading) - math.cos(new_heading))
        else:
            new_heading = cd.heading - delta_phi
            end_x = start_point.x() + radius * (math.sin(cd.heading) + math.sin(new_heading))
            end_y = start_point.y() - radius * (math.cos(cd.heading) - math.cos(new_heading))

    new_heading = (new_heading + 2 * math.pi) % (2 * math.pi)  # Normalize to [0, 2*pi)

    return QgsPoint(end_x, end_y), new_heading
    
def calculate_curve(start_point: QgsPoint, cd: CurveData) -> tuple[QgsCurve, float]:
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
    if cd.direction == TurnDirection.NONE:
        curve = QgsLineString([start_point, end_point])
    else:
        control_point = calculate_control_point(start_point, end_point, cd.banking_angle)
        curve = QgsLineString(catmullrom.catmull_rom_spline([start_point, control_point, end_point], 5, 0.5))

    return curve, new_heading

class LineSegment():
    def __init__(self, curve: QgsCurve, cd: CurveData):
        self.curve = curve
        self.cd = cd

    def length(self) -> float:
        """Calculate the length of the segment."""
        return self.curve.length()


    def interpolate(self, t: int) -> QgsPoint | None:
        """Interpolate a point along the segment based on time."""
        distance = (t - self.cd.start_time)
        return self.curve.interpolatePoint(distance)

    def update_end_point(self, new_end_point: QgsPoint):
        """
        Update the end point and adjust the duration based on the new end point.
        
        Parameters:
        new_end_point (QgsPoint): The new end point of the segment.
        """
        self.end_point = new_end_point
        self.cd.duration = int(self.length() / self.cd.speed)

    def __repr__(self) -> str:
        return (f"LineSegment(start_time={self.cd.start_time}, end_time={self.cd.end_time},\n"
                f"curve={self.curve},\nspeed={self.cd.speed}, banking_angle={self.cd.banking_angle})")

class TimeScaleLine():
    def __init__(self, line: QgsCurve, color: QColor = QColor("blue"), initial_speed: float = 1.0):
        """
        Initialize the TimeScaleLine.

        Parameters:
        line (QgsCurve): The initial line geometry.
        color (QColor): The color for ticks and annotations.
        initial_speed (float): The initial speed for the segments.
        """

        self.color = color
        self.initial_speed = initial_speed
        self.segments: list[LineSegment] = []
        
        self.current_speed = initial_speed
        self.heading = 0.0
        # Calculate the initial heading. Is assumed to be a straight line
        self.heading = math.atan2(line.endPoint().y() - line.startPoint().y(), line.endPoint().x() - line.startPoint().x())
        # Initialize with the initial line segment
        self.add_segment(line.startPoint(), CurveData(initial_speed, 0, int(line.length() / initial_speed), 0.0, TurnDirection.NONE, self.heading))

        # Create a vector layer to hold the line and ticks
        self.layer = QgsVectorLayer("LineString?crs=EPSG:4326", "TimeScaleLine", "memory")
        self.provider = self.layer.dataProvider()

        # Add the main line feature
        self.update_main_line()

        # Add tick features
        self.add_ticks()

        # Add the layer to the project
        QgsProject.instance().addMapLayer(self.layer)
    
    def add_segment(self, start_point: QgsPoint, cd: CurveData):
        """
        Add a new segment to the line, ensuring segments are ordered by time and handle overlaps.

        Parameters:
        start_point (QgsPoint): The start point of the segment.
        cd (CurveData): The curve data for the segment.
        """
        # Calculate the end point and curve of the segment
        curve, new_heading = calculate_curve(start_point, cd)
        new_segment = LineSegment(curve, cd)

        # Merge segments if needed
        merged_segments = []
        if not self.segments:
            merged_segments.append(new_segment)
        else:
            for segment in self.segments:
                if cd.start_time >= segment.cd.end_time or cd.end_time <= segment.cd.start_time:
                    # No overlap
                    merged_segments.append(new_segment)
                    merged_segments.append(segment)
               
                elif cd.start_time > segment.cd.start_time and cd.end_time < segment.cd.end_time:
                    # The beginning of the current segment
                    new_cd = CurveData(segment.cd.speed, segment.cd.start_time, cd.start_time, segment.cd.banking_angle, segment.cd.direction, segment.cd.heading)
                    new_curve, new_heading = calculate_curve(segment.curve.startPoint(), new_cd)
                    merged_segments.append(LineSegment(new_curve, new_cd))

                    # the new segment
                    new_cd = CurveData(cd.speed, cd.start_time, cd.end_time, cd.banking_angle, cd.direction, new_heading)
                    merged_segments.append(LineSegment(curve, new_cd))

                    # the rest of the current segment
                    new_cd = CurveData(segment.cd.speed, cd.end_time, segment.cd.end_time, segment.cd.banking_angle, segment.cd.direction, new_heading)
                    new_curve, new_heading = calculate_curve(new_curve.endPoint(), new_cd)
                    merged_segments.append(LineSegment(new_curve, new_cd))

                elif cd.start_time > segment.cd.start_time:
                    # Overwrite the beginning of the current segment
                    new_cd = CurveData(segment.cd.speed, segment.cd.start_time, cd.start_time, segment.cd.banking_angle, segment.cd.direction, segment.cd.heading)
                    new_curve, new_heading = calculate_curve(segment.curve.startPoint(), new_cd)
                    merged_segments.append(LineSegment(new_curve, new_cd))
                    
                    # the new segment
                    new_cd = CurveData(cd.speed, cd.start_time, cd.end_time, cd.banking_angle, cd.direction, new_heading)
                    new_curve, new_heading = calculate_curve(new_curve.startPoint(), new_cd)
                    merged_segments.append(LineSegment(new_curve, new_cd))

                elif cd.start_time < segment.cd.end_time and segment.curve.startPoint() != new_segment.curve.startPoint():
                    # Overwrite end of the current segment
                    new_cd = CurveData(segment.cd.speed, segment.cd.start_time, cd.start_time, segment.cd.banking_angle, segment.cd.direction, segment.cd.heading)
                    new_curve, new_heading = calculate_curve(segment.curve.startPoint(), new_cd)
                    merged_segments.append(LineSegment(new_curve, new_cd))

                    # the new segment
                    new_cd = CurveData(cd.speed, cd.start_time, cd.end_time, cd.banking_angle, cd.direction, new_heading)
                    new_curve, new_heading = calculate_curve(new_curve.endPoint(), new_cd)
                    merged_segments.append(LineSegment(new_curve, new_cd))
                else:
                    merged_segments.append(new_segment)
                self.heading = new_heading

        # Insert the new segment and sort by start_time
        self.segments = merged_segments
        self.segments.sort(key=lambda seg: seg.cd.start_time)

        # Update subsequent segments if needed
        self._update_subsequent_segments()

    def modify_segment(self, index: int, start_time: int, duration: int, banking_angle: float, dir: TurnDirection):
        """
        Modify an existing segment and adjust subsequent segments.

        Parameters:
        index (int): The index of the segment to modify.
        start_time (int): The new start time of the segment.
        duration (int): The new end time of the segment.
        banking_angle (float): The new banking_angle of the curve.
        dir (TurnDirection): The new direction of the curve.
        """
        if index < 0 or index >= len(self.segments):
            raise IndexError("Segment index out of range.")

        segment = self.segments[index]
        start_point = segment.curve.startPoint()

        # Remove the existing segment
        self.segments.pop(index)

        # Add the modified segment
        self.add_segment(start_point, CurveData(self.current_speed, start_time, duration, banking_angle, dir, self.heading))

        # Redraw the line and ticks
        self.provider.deleteFeatures([feature.id() for feature in self.layer.getFeatures()])
        self.update_main_line()
        self.add_ticks()

    def _update_subsequent_segments(self):
        """Update subsequent segments to ensure continuity."""
        for i in range(len(self.segments) - 1):
            s0 = self.segments[i]
            s1 = self.segments[i + 1]

            if s0.curve.endPoint() != s1.curve.startPoint() or s0.cd.end_time != s1.cd.start_time:
                print(f"Adjusting segment {i + 1} to match segment {i} {s0.curve.endPoint()} != {s1.curve.startPoint()} or {s0.cd.end_time} != {s1.cd.start_time}")
                s1duration = int(s1.duration())
                s1.cd = CurveData(s1.cd.speed, s0.cd.end_time, s0.cd.end_time + s1duration, s1.cd.banking_angle, s1.cd.direction, s1.cd.heading)
                s1.curve, self.heading = calculate_curve(s0.curve.endPoint(), s1.cd)

    def time_to_length(self, t: int) -> float:
        """
        Convert a time value to length along the line.

        Parameters:
        t (int): The time value.

        Returns:
        float: The length along the line corresponding to the time value.
        """
        length = 0
        for segment in self.segments:
            if segment.cd.start_time <= t <= segment.cd.duration:
                length += segment.interpolate(t).distance(segment.curve.startPoint())
                break
            else:
                length += segment.length()
        return length

    def get_point_at_time(self, t: int) -> QgsPoint | None:
        """
        Get a QgsPoint at a specified time along the line.

        Parameters:
        t (int): The time value.

        Returns:
        QgsPoint: The point along the line corresponding to the time value.
        None: If the time value is outside the range of the line.
        """

        for segment in self.segments:
            if segment.cd.start_time <= t <= segment.cd.end_time():
                return segment.interpolate(t)
        return None

    def get_tangent_at_time(self, t: int, epsilon: float = 1e-6) -> tuple[float, float]:
        """
        Get the tangent direction at a specific time along the line.

        Parameters:
        t (int): The time value.
        epsilon (float): A small value to calculate the derivative.

        Returns:
        tuple[float, float]: The tangent direction as a tuple (dx, dy).
        """
        point1 = self.get_point_at_time(t)
        point2 = self.get_point_at_time(t + epsilon)
        if point2 == None:
            # can't move past last point in the line. try using negative epsilon
            point2 = self.get_point_at_time(t - epsilon)

        if point1 is None or point2 is None:
            return math.nan, math.nan
        
        dx = point2.x() - point1.x()
        dy = point2.y() - point1.y()
        return dx, dy

    def get_tick_interval(self, t: int) -> int:
        """
        Get the tick interval based on the time, using a progressive scale.

        Parameters:
        t (int): The time value.

        Returns:
        int: The tick interval.
        """
        if t < 10:
            return 1
        return 30

    def update_main_line(self):
        """Update the main line feature in the vector layer."""
        line = QgsLineString()
        for segment in self.segments:
            line.addVertex(segment.curve.startPoint())
            line.addVertex(segment.curve.endPoint())
        feature = QgsFeature()
        feature.setGeometry(line)
        feature.setAttributes([0])  # Attribute to identify main line
        self.provider.addFeatures([feature])

    def add_ticks(self):
        """Add tick features to the vector layer."""
        current_time = 0
        while current_time <= self.segments[-1].cd.duration:
            tick_interval = self.get_tick_interval(current_time)
            point = self.get_point_at_time(current_time)
            if point is None:
                raise ValueError(f"There is no point at {current_time}")

            tangent = self.get_tangent_at_time(current_time)
            if tangent[0] is math.nan or tangent[1] is math.nan:
                raise ValueError(f"Could not find a tangent of time {current_time}")
            perpendicular = (-tangent[1], tangent[0])
            norm = math.sqrt(perpendicular[0]**2 + perpendicular[1]**2)
            perpendicular = (perpendicular[0] / norm, perpendicular[1] / norm)
            tick = QgsLineString()
            tick.addVertex(QgsPoint(point.x() + perpendicular[0] * -5, point.y() + perpendicular[1] * -5))
            tick.addVertex(QgsPoint(point.x() + perpendicular[0] * 5, point.y() + perpendicular[1] * 5))
            tick_feature = QgsFeature()
            tick_feature.setGeometry(tick)
            tick_feature.setAttributes([1])  # Attribute to identify tick
            self.provider.addFeatures([tick_feature])

            # Add label as a text annotation
            annotation = QgsTextAnnotation()
            text_document = QTextDocument(f'{int(current_time)}s')
            annotation.setDocument(text_document)
            annotation.setMapPosition(QgsPointXY(point))
            annotation.setFrameSizeMm(QSizeF(10, 10))
            annotation.setFrameOffsetFromReferencePointMm(QPointF(0, 10))
            QgsProject.instance().annotationManager().addAnnotation(annotation)

            current_time += tick_interval

    def add_curve(self, start_time: int, duration: int, banking_angle: float, dir: TurnDirection):
        """
        Add a curve to the main line based on the start time, end time banking angle and a direction.

        Parameters:
        start_time (int): The start time of the curve.
        duration (int): The end time of the curve.
        banking_angle (float): The banking_angle of the curve.
        dir (TurnDirection): The direction of the curve.
        """
        cd = CurveData(self.current_speed, start_time, duration, banking_angle, dir, self.heading)
        self.__add_curve_with_curve_data(cd)

    def __add_curve_with_curve_data(self, cd: CurveData):
        """
        Add a curve to the main line based on the curve data.

        Parameters:
        cd (CurveData): The curve data for the curve.
        """
        start_point = self.get_point_at_time(cd.start_time)
        if start_point is None:
            raise ValueError(f"Could not find a point in the line for time {cd.start_time}")

        cd = CurveData(self.current_speed, start_time, end_time, banking_angle, dir, self.heading)
        self.add_segment(start_point, cd)

        self.provider.deleteFeatures([feature.id() for feature in self.layer.getFeatures()])
        self.update_main_line()
        self.add_ticks()

    def set_speed(self, speed: float):
        """
        Set the speed for all subsequent segments.

        Parameters:
        speed (float): The new speed for subsequent segments.
        """
        self.current_speed = speed

    def render(self, context, layer):
        """
        Render the line and ticks on the map canvas.

        Parameters:
        context: The rendering context.
        layer: The layer to render.
        """

        # Define symbols for the main line and ticks
        main_line_symbol = QgsSymbol.defaultSymbol(self.layer.geometryType())
        main_line_symbol.setColor(QColor("white"))

        tick_symbol = QgsSymbol.defaultSymbol(self.layer.geometryType())
        tick_symbol.setColor(self.color)

        # Create categories for the renderer
        categories = [
            QgsRendererCategory(0, main_line_symbol, "Main Line"),
            QgsRendererCategory(1, tick_symbol, "Ticks")
        ]

        # Create the categorized renderer
        renderer = QgsCategorizedSymbolRenderer("type", categories)
        self.layer.setRenderer(renderer)

        context.mapCanvas().refresh()

    def get_curve_data(self, point: QgsPoint) -> CurveData | None:
        """
        Get the curve data for a point on the line.

        Parameters:
        point (QgsPoint): The point on the line.

        Returns:
        CurveData: The curve data for the segment at the point.
        Note: the first segment containing the point is returned.
        """
        for segment in self.segments:
            for t in range(segment.cd.start_time, segment.cd.duration):
                interpolated_point = segment.interpolate(t)
                if point.distance(interpolated_point) < 5:
                    return segment.cd
        return None
    
    def __repr__(self) -> str:
        return (f"TimeScaleLine(color={self.color.name()}, initial_speed={self.initial_speed},\n"
                f"segments={self.segments})")
